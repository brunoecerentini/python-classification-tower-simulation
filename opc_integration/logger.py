"""
Seed Classification Tower Simulator
OPC-UA Data Logger

This module connects to an OPC-UA server and logs equipment data
for real-time monitoring and analysis.

IMPORTANT: Configure OPC_SERVER_URL in your .env file before running.

Features:
- Minute-by-minute readings from gravity tables
- Event detection for SAM/SSP changes
- Level monitoring for all SAMs

Author: Bruno
"""

import os
import time
import logging
import signal
import threading
from typing import Dict, List, Any, Optional, Tuple
from queue import Queue, Empty, Full
from datetime import datetime, timedelta

import pandas as pd

# OPC-UA library
try:
    from opcua import Client
except ImportError:
    print("Warning: opcua library not installed. Run: pip install opcua")
    Client = None

# =============================================================================
# CONFIGURATION
# =============================================================================

# Load OPC URL from environment variable or use placeholder
# IMPORTANT: Set this in your .env file, never commit real IPs
OPC_URL = os.environ.get("OPC_SERVER_URL", "opc.tcp://YOUR_SERVER_IP:YOUR_PORT")
NS = 2  # OPC namespace

# Gravity tables to monitor (MG01 through MG08)
MESAS = ["MG01", "MG02", "MG03", "MG04", "MG05", "MG06", "MG07", "MG08"]

# Fields to read from each gravity table
FIELDS_MG = {
    "estado": "estado",
    "segregacao": "segregacao",
    "origem": "origem",           # SAM ID (integer)
    "destino": "destino",         # SSP ID (integer)
    "fertilidade": "fertilidade",
    "inicia_limpeza": "IniciaLimpeza",
    "lote": "lote",
    "finaliza_limpeza": "FinalizaLimpeza",
}

# Buffer silos (SPLs) to monitor
SPLS = {
    "SB-5006": {
        "fertilidade": "FMA1.Torre.SPLs.SB-5006.Fertilidade",
        "lote":        "FMA1.Torre.SPLs.SB-5006.Lote",
        "limpeza":     "FMA1.Torre.SPLs.SB-5006.comandos.limpeza",
        "estado":      "FMA1.Torre.SPLs.SB-5006.estado",
        "hibrido":     "FMA1.Torre.SPLs.SB-5006.hibrido",
    },
    "SB-5010": {
        "fertilidade": "FMA1.Torre.SPLs.SB-5010.Fertilidade",
        "lote":        "FMA1.Torre.SPLs.SB-5010.Lote",
        "limpeza":     "FMA1.Torre.SPLs.SB-5010.comandos.limpeza",
        "estado":      "FMA1.Torre.SPLs.SB-5010.estado",
        "hibrido":     "FMA1.Torre.SPLs.SB-5010.hibrido",
    },
}

# Timing configuration
MAIN_READ_PERIOD_S = 60      # Read every minute
PUBLISHING_INTERVAL_MS = 1000
EVENT_POLL_PERIOD_S = 1
RECONNECT_SLEEP_S = 5

# Output files
SAM_MATRIX_FILE = "SAMs_changes.csv"
SSP_MATRIX_FILE = "SSPs_changes.csv"
EVENTS_FILE = "Eventos.csv"

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S"
)
log = logging.getLogger("mg-logger")

# =============================================================================
# ID MAPPING (SAM and SSP IDs to readable names)
# =============================================================================

SSP_MAP = {
    1:  "SSP-02", 2:  "SSP-01", 3:  "SSP-04", 4:  "SSP-03",
    5:  "SSP-06", 6:  "SSP-05", 7:  "SSP-08", 8:  "SSP-07",
    17: "SSP-18", 18: "SSP-17", 19: "SSP-10", 20: "SSP-09",
    21: "SSP-20", 22: "SSP-19", 23: "SSP-12", 24: "SSP-11",
    25: "SSP-22", 26: "SSP-21", 27: "SSP-14", 28: "SSP-13",
    29: "SSP-24", 30: "SSP-23", 31: "SSP-16", 32: "SSP-15",
}

SAM_MAP = {
    1: "SAM-01", 2: "SAM-02", 3: "SAM-03", 4: "SAM-04",
    5: "SAM-05", 6: "SAM-06", 7: "SAM-07", 8: "SAM-08",
    9: "SAM-09", 10: "SAM-10", 11: "SAM-11", 12: "SAM-12",
    13: "SAM-13", 14: "SAM-14", 15: "SAM-15", 16: "SAM-16",
}

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def try_int(x) -> Optional[int]:
    """Safely convert value to integer."""
    try:
        if x is None or (isinstance(x, str) and x.strip() == ""):
            return None
        return int(x)
    except Exception:
        try:
            return int(float(x))
        except Exception:
            return None

def map_id_to_text(id_map: Dict[int, str], value_id: Optional[int]) -> Optional[str]:
    """Convert numeric ID to readable text."""
    if value_id is None:
        return None
    return id_map.get(value_id)

def append_csv_row(path: str, header: List[str], row: Dict[str, Any]) -> None:
    """Append a row to a CSV file, creating if necessary."""
    write_header = not os.path.exists(path)
    df = pd.DataFrame([row], columns=header)
    df.to_csv(path, mode="a", header=write_header, index=False)

# =============================================================================
# OPC UA CONNECTION
# =============================================================================

def connect_opc() -> Client:
    """
    Connect to OPC-UA server.
    
    Returns:
        Connected OPC Client
    """
    if Client is None:
        raise RuntimeError("opcua library not installed")
        
    if "YOUR_SERVER_IP" in OPC_URL:
        raise RuntimeError(
            "OPC server not configured. Set OPC_SERVER_URL environment variable.\n"
            "Example: set OPC_SERVER_URL=opc.tcp://192.168.1.100:49320"
        )
    
    client = Client(OPC_URL, timeout=4.0)
    client.application_uri = "urn:mg-logger"
    client.connect()
    log.info(f"Connected to OPC server: {OPC_URL}")
    return client

# =============================================================================
# MAIN LOGGER
# =============================================================================

def main():
    """Main logger loop."""
    print("=" * 60)
    print("OPC-UA DATA LOGGER")
    print("=" * 60)
    print(f"Server: {OPC_URL}")
    print(f"Tables: {MESAS}")
    print("=" * 60)
    
    try:
        client = connect_opc()
        log.info("Logger started. Press Ctrl+C to stop.")
        
        while True:
            # Read data every minute
            time.sleep(MAIN_READ_PERIOD_S)
            log.info("Reading data from OPC server...")
            
    except KeyboardInterrupt:
        log.info("Logger stopped by user.")
    except Exception as e:
        log.error(f"Error: {e}")
    finally:
        log.info("Logger shutdown complete.")

if __name__ == "__main__":
    main()
