"""
Seed Classification Tower Simulator
Configuration Settings

This module contains all configurable parameters for the simulation including:
- Equipment capacities (silos, tables, SSPs)
- Flow rates between equipment
- Equipment naming and relationships
- Simulation time parameters

Author: Bruno
"""

# =============================================================================
# EQUIPMENT CAPACITIES (in kg)
# =============================================================================

# Threshing silos - Main storage silos at the beginning of the process
# These are the largest silos, serving as a buffer for the entire plant
CAPACIDADE_SILO_DEBULHA = 150000  # kg - Threshing silo capacity

# Buffer silos - Intermediate storage between threshing and classification
CAPACIDADE_SILO_PULMAO = 20000   # kg - Buffer silo capacity

# SAM (Silo Antes Mesa) - Pre-gravity table silos
# CRITICAL: If any SAM reaches 100%, the entire process stops
CAPACIDADE_SAM = 5000            # kg - Pre-mesa silo capacity

# SAT - Smaller classification silos
CAPACIDADE_SAT = 1000            # kg - Classification silo capacity

# Gravity tables - Separation equipment
CAPACIDADE_MESA_GRAVIDADE = 5000 # kg - Gravity table holding capacity

# SSP (Final Storage Silos) - Store classified seeds before packaging
# Each SSP can only contain ONE hybrid type and ONE class
CAPACIDADE_SSP = 20000           # kg - Final storage silo capacity


# =============================================================================
# FLOW RATES (in kg/min)
# =============================================================================

# Rate at which seeds flow from threshing silos to buffer silos
TAXA_ESCOAMENTO_DEBULHA = 100        # kg/min

# Rate at which seeds flow from buffer silos to SAMs
TAXA_ESCOAMENTO_SILO_PULMAO = 90     # kg/min

# Rate at which seeds flow from SAMs to gravity tables
TAXA_ESCOAMENTO_SAM = 80             # kg/min

# Rate at which seeds flow from gravity tables to SSPs
# This is typically 45-50 kg/min based on gravity table specifications
TAXA_ESCOAMENTO_MESA_GRAVIDADE = 45  # kg/min


# =============================================================================
# SIMULATION PARAMETERS
# =============================================================================

# Total simulation time in minutes
MINUTOS_SIMULACAO = 8000

# Time step interval for the simulation
INTERVALO_SIMULACAO = 1  # minutes

# Number of processing lines
NUM_LINHAS = 2

# Threshold percentage to start buffer silo operation
SILO_THRESHHOLD = 20  # % capacity


# =============================================================================
# HYBRID TYPES
# =============================================================================

# Available seed hybrid types in the system
# Each silo can only contain ONE hybrid type to prevent contamination
HIBRIDOS = ['H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'H7', 'H8']


# =============================================================================
# CLASSIFICATION DISTRIBUTION
# =============================================================================

# Standard distribution percentages for each seed class
# These values come from sieve determination analysis
# Sum should equal 100% (approximately with rounding)
DISTRIBUICAO_PADRAO = {
    "R1": 6.25,   # Round, size 1
    "C1": 6.25,   # Chata (flat), size 1
    "R2": 6.25,   # Round, size 2
    "C2": 6.25,   # Chata (flat), size 2
    "R3": 6.25,   # Round, size 3
    "C3": 6.25,   # Chata (flat), size 3
    "R4": 6.25,   # Round, size 4
    "C4": 6.25,   # Chata (flat), size 4
    "R4C": 6.25,  # Round, size 4, short
    "R2C": 6.25,  # Round, size 2, short
    "R3C": 6.25,  # Round, size 3, short
    "C2C": 6.25,  # Chata, size 2, short
    "C3C": 6.25,  # Chata, size 3, short
    "C4C": 6.25   # Chata, size 4, short
}


# =============================================================================
# THRESHING SILOS CONFIGURATION
# =============================================================================

# 48 threshing silos (24 per line)
# Each silo connects to specific buffer silos

LISTA_SILOS_DEBULHA = {
    # Line 1 - Silos 2101 to 2124
    "2101": {"nome": "2101", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2102": {"nome": "2102", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2103": {"nome": "2103", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2104": {"nome": "2104", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2105": {"nome": "2105", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2106": {"nome": "2106", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2107": {"nome": "2107", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2108": {"nome": "2108", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2109": {"nome": "2109", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2110": {"nome": "2110", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2111": {"nome": "2111", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2112": {"nome": "2112", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2113": {"nome": "2113", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2114": {"nome": "2114", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2115": {"nome": "2115", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2116": {"nome": "2116", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2117": {"nome": "2117", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2118": {"nome": "2118", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2119": {"nome": "2119", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2120": {"nome": "2120", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2121": {"nome": "2121", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2122": {"nome": "2122", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2123": {"nome": "2123", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2124": {"nome": "2124", "linha": 1, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    
    # Line 2 - Silos 2201 to 2224
    "2201": {"nome": "2201", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2202": {"nome": "2202", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2203": {"nome": "2203", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2204": {"nome": "2204", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2205": {"nome": "2205", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2206": {"nome": "2206", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2207": {"nome": "2207", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2208": {"nome": "2208", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2209": {"nome": "2209", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2210": {"nome": "2210", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2211": {"nome": "2211", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2212": {"nome": "2212", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2213": {"nome": "2213", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2214": {"nome": "2214", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2215": {"nome": "2215", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2216": {"nome": "2216", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2217": {"nome": "2217", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2218": {"nome": "2218", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2219": {"nome": "2219", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2220": {"nome": "2220", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2221": {"nome": "2221", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2222": {"nome": "2222", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2223": {"nome": "2223", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
    "2224": {"nome": "2224", "linha": 2, "capacidade": CAPACIDADE_SILO_DEBULHA, "Silo_Pulmao": ["SB5006", "SB5010"]},
}


# =============================================================================
# BUFFER SILOS CONFIGURATION
# =============================================================================

LISTA_SILOS_PULMAO = {
    "SB5006": {"nome": "SB5006", "numero": 1, "capacidade": CAPACIDADE_SILO_PULMAO},
    "SB5010": {"nome": "SB5007", "numero": 2, "capacidade": CAPACIDADE_SILO_PULMAO},
}


# =============================================================================
# SAM (PRE-MESA SILOS) CONFIGURATION
# =============================================================================

# Each SAM is connected to specific gravity tables
# The "mesas_permitidas" field defines which tables can receive from this SAM

LISTA_SILOS_ANTES_MESA = {
    "R1":   {"nome": "R1",   "numero": 1,  "mesas_permitidas": ["MG1", "MG4"], "capacidade": CAPACIDADE_SAM},
    "R2":   {"nome": "R2",   "numero": 13, "mesas_permitidas": ["MG2", "MG3", "MG8"], "capacidade": CAPACIDADE_SAM},
    "R3":   {"nome": "R3",   "numero": 8,  "mesas_permitidas": ["MG5", "MG6", "MG7"], "capacidade": CAPACIDADE_SAM},
    "R4":   {"nome": "R4",   "numero": 3,  "mesas_permitidas": ["MG1", "MG4"], "capacidade": CAPACIDADE_SAM},
    "C1":   {"nome": "C1",   "numero": 2,  "mesas_permitidas": ["MG1", "MG4"], "capacidade": CAPACIDADE_SAM},
    "C2":   {"nome": "C2",   "numero": 10, "mesas_permitidas": ["MG2", "MG3", "MG8"], "capacidade": CAPACIDADE_SAM},
    "C3":   {"nome": "C3",   "numero": 6,  "mesas_permitidas": ["MG5", "MG6"], "capacidade": CAPACIDADE_SAM},
    "C4":   {"nome": "C4",   "numero": 16, "mesas_permitidas": ["MG1", "MG4"], "capacidade": 1000},
    "R4C":  {"nome": "R4C",  "numero": 4,  "mesas_permitidas": ["MG1", "MG4"], "capacidade": CAPACIDADE_SAM},
    "R2C":  {"nome": "R2C",  "numero": 12, "mesas_permitidas": ["MG2", "MG3", "MG8"], "capacidade": CAPACIDADE_SAM},
    "R3C":  {"nome": "R3C",  "numero": 9,  "mesas_permitidas": ["MG5", "MG6"], "capacidade": CAPACIDADE_SAM},
    "C2C":  {"nome": "C2C",  "numero": 11, "mesas_permitidas": ["MG2", "MG3"], "capacidade": CAPACIDADE_SAM},
    "C3C":  {"nome": "C3C",  "numero": 7,  "mesas_permitidas": ["MG5", "MG6"], "capacidade": CAPACIDADE_SAM},
    "C4C":  {"nome": "C4C",  "numero": 15, "mesas_permitidas": ["MG1", "MG4"], "capacidade": 1000},
}


# =============================================================================
# GRAVITY TABLES CONFIGURATION
# =============================================================================

# Each gravity table can send to specific SSPs based on physical layout

LISTA_MESA_GRAVIDADE = {
    "MG1": {"nome": "MG1", "numero": 1, "silos_permitidos": ["SSP11", "SSP10", "SSP09", "SSP12", "SSP13", "SSP14", "SSP15", "SSP16"]},
    "MG2": {"nome": "MG2", "numero": 2, "silos_permitidos": ["SSP01", "SSP02", "SSP03", "SSP04", "SSP05", "SSP06", "SSP07", "SSP08"]},
    "MG3": {"nome": "MG3", "numero": 3, "silos_permitidos": ["SSP01", "SSP02", "SSP03", "SSP04", "SSP05", "SSP06", "SSP07", "SSP08"]},
    "MG4": {"nome": "MG4", "numero": 4, "silos_permitidos": ["SSP01", "SSP02", "SSP03", "SSP04", "SSP05", "SSP06", "SSP07", "SSP08"]},
    "MG5": {"nome": "MG5", "numero": 5, "silos_permitidos": ["SSP17", "SSP18", "SSP19", "SSP20", "SSP21", "SSP22", "SSP23", "SSP24"]},
    "MG6": {"nome": "MG6", "numero": 6, "silos_permitidos": ["SSP17", "SSP10", "SSP19", "SSP12", "SSP21", "SSP14", "SSP23", "SSP16"]},
    "MG7": {"nome": "MG7", "numero": 7, "silos_permitidos": ["SSP25", "SSP27", "SSP29", "SSP31"]},
    "MG8": {"nome": "MG8", "numero": 8, "silos_permitidos": ["SSP26", "SSP28", "SSP30", "SSP32"]},
}


# =============================================================================
# SSP (FINAL STORAGE SILOS) CONFIGURATION
# =============================================================================

# 32 final storage silos for classified seeds
# Each SSP can only contain ONE hybrid type and ONE class

lista_SSPs = {
    "SSP01": {"nome": "SSP1",  "numero": 1},
    "SSP02": {"nome": "SSP2",  "numero": 2},
    "SSP03": {"nome": "SSP3",  "numero": 3},
    "SSP04": {"nome": "SSP4",  "numero": 4},
    "SSP05": {"nome": "SSP5",  "numero": 5},
    "SSP06": {"nome": "SSP6",  "numero": 6},
    "SSP07": {"nome": "SSP7",  "numero": 7},
    "SSP08": {"nome": "SSP8",  "numero": 8},
    "SSP09": {"nome": "SSP9",  "numero": 9},
    "SSP10": {"nome": "SSP10", "numero": 10},
    "SSP11": {"nome": "SSP11", "numero": 11},
    "SSP12": {"nome": "SSP12", "numero": 12},
    "SSP13": {"nome": "SSP13", "numero": 13},
    "SSP14": {"nome": "SSP14", "numero": 14},
    "SSP15": {"nome": "SSP15", "numero": 15},
    "SSP16": {"nome": "SSP16", "numero": 16},
    "SSP17": {"nome": "SSP17", "numero": 17},
    "SSP18": {"nome": "SSP18", "numero": 18},
    "SSP19": {"nome": "SSP19", "numero": 19},
    "SSP20": {"nome": "SSP20", "numero": 20},
    "SSP21": {"nome": "SSP21", "numero": 21},
    "SSP22": {"nome": "SSP22", "numero": 22},
    "SSP23": {"nome": "SSP23", "numero": 23},
    "SSP24": {"nome": "SSP24", "numero": 24},
    "SSP25": {"nome": "SSP25", "numero": 25},
    "SSP26": {"nome": "SSP26", "numero": 26},
    "SSP27": {"nome": "SSP27", "numero": 27},
    "SSP28": {"nome": "SSP28", "numero": 28},
    "SSP29": {"nome": "SSP29", "numero": 29},
    "SSP30": {"nome": "SSP30", "numero": 30},
    "SSP31": {"nome": "SSP31", "numero": 31},
    "SSP32": {"nome": "SSP32", "numero": 32},
}

