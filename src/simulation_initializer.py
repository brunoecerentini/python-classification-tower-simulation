"""
Seed Classification Tower Simulator
Simulation Initializer

This module is responsible for instantiating and configuring all simulation
components (Threshing Silos, Buffer Silos, SAMs, Gravity Tables, SSPs) from
the configuration file. It prepares the simulation environment.

Author: Bruno
"""

import random
import sys
sys.path.append("..")

from config.settings import *
from src.models.equipment_classes import (
    SiloDebulha,
    SiloPulmao, 
    SiloAntesMesa,
    MesaGravitacional,
    SiloFinalSSP
)
from src.models.equipment_base import LoteSementes
from src.models.process_controller import Processo


def iniciar_simulacao() -> dict:
    """
    Initialize and return all simulation objects.
    
    Creates instances of all equipment according to configuration,
    initializes threshing silos with random hybrids (for testing),
    and sets up the process controller.
    
    Returns:
        dict: Dictionary containing all simulation objects:
            - silos_debulha: Threshing silos
            - silos_pulmao: Buffer silos
            - silos_antes_mesa: SAMs (pre-table silos)
            - mesas: Gravity tables
            - ssps: Final storage silos
            - processo: Process controller
    """
    process = Processo()
    
    # =========================================================================
    # 1) Initialize Threshing Silos
    # =========================================================================
    # Each silo gets a random hybrid for testing purposes.
    # In production, this would come from actual inventory data.
    
    silos_debulha = {}
    for silo_name, silo_config in LISTA_SILOS_DEBULHA.items():
        # Assign random hybrid for simulation
        selected_hybrid = random.choice(HIBRIDOS)
        
        silo = SiloDebulha(
            name=silo_name,
            capacity=silo_config["capacidade"],
            hybrid=selected_hybrid
        )
        
        # Initialize with full capacity of unclassified seeds
        initial_batch = LoteSementes(
            selected_hybrid, 
            "INDEFINIDO",  # Unclassified
            CAPACIDADE_SILO_DEBULHA, 
            origem=silo_name
        )
        silo.armazena_lote(initial_batch)
        silos_debulha[silo_name] = silo

    # =========================================================================
    # 2) Initialize Buffer Silos
    # =========================================================================
    silos_pulmao = {}
    for silo_name, silo_config in LISTA_SILOS_PULMAO.items():
        silo = SiloPulmao(
            name=silo_name, 
            capacity=silo_config["capacidade"]
        )
        silos_pulmao[silo_name] = silo

    # Initialize classification status
    process.status_classificacao = "parado"

    # =========================================================================
    # 3) Initialize SAMs (Pre-Table Silos)
    # =========================================================================
    silos_antes_mesa = {}
    for sam_name, sam_config in LISTA_SILOS_ANTES_MESA.items():
        sam = SiloAntesMesa(
            name=sam_name,
            capacity=sam_config["capacidade"],
            allowed_classes=None,
            allowed_tables=sam_config["mesas_permitidas"]
        )
        silos_antes_mesa[sam_name] = sam

    # =========================================================================
    # 4) Initialize Gravity Tables
    # =========================================================================
    mesas = {}
    for table_name, table_config in LISTA_MESA_GRAVIDADE.items():
        # Get allowed SSPs from config
        if "SSPs_permitidas" in table_config:
            allowed_ssps = table_config["SSPs_permitidas"]
        elif "silos_permitidos" in table_config:
            allowed_ssps = table_config["silos_permitidos"]
        else:
            allowed_ssps = []

        table = MesaGravitacional(
            name=table_name,
            capacity=CAPACIDADE_MESA_GRAVIDADE,
            allowed_ssps=allowed_ssps
        )
        mesas[table_name] = table

    # Initialize table status
    process.status_mesa = "parado"

    # =========================================================================
    # 5) Initialize SSPs (Final Storage Silos)
    # =========================================================================
    ssps = {}
    for ssp_name, ssp_config in lista_SSPs.items():
        ssp = SiloFinalSSP(
            name=ssp_name, 
            capacity=CAPACIDADE_SSP
        )
        ssps[ssp_name] = ssp

    # Initialize SSP and final status
    process.status_ssp = "parado"
    process.status_final = "parado"

    # =========================================================================
    # Return all initialized objects
    # =========================================================================
    return {
        "silos_debulha": silos_debulha,
        "silos_pulmao": silos_pulmao,
        "silos_antes_mesa": silos_antes_mesa,
        "mesas": mesas,
        "ssps": ssps,
        "processo": process
    }


if __name__ == "__main__":
    # Quick test of initialization
    environment = iniciar_simulacao()
    
    print("=" * 60)
    print("Simulation Environment Initialized Successfully")
    print("=" * 60)
    print(f"Threshing Silos: {len(environment['silos_debulha'])} silos")
    print(f"  - Names: {list(environment['silos_debulha'].keys())[:5]}...")
    print(f"Buffer Silos: {len(environment['silos_pulmao'])} silos")
    print(f"  - Names: {list(environment['silos_pulmao'].keys())}")
    print(f"SAMs: {len(environment['silos_antes_mesa'])} silos")
    print(f"  - Names: {list(environment['silos_antes_mesa'].keys())}")
    print(f"Gravity Tables: {len(environment['mesas'])} tables")
    print(f"  - Names: {list(environment['mesas'].keys())}")
    print(f"SSPs: {len(environment['ssps'])} silos")
    print(f"  - Names: {list(environment['ssps'].keys())[:8]}...")
    print("=" * 60)

