"""
Seed Classification Tower Simulator
Base Equipment Classes

This module defines the foundational classes for all equipment in the seed
classification process. These base classes provide common functionality for:
- Inventory management
- Capacity tracking
- State logging
- Batch operations

Author: Bruno
"""

import sys
sys.path.append("../..")
from config.settings import *


class SeedBatch:
    """
    Represents a batch (or fraction) of seeds containing:
    - hybrid: The seed hybrid type (e.g., H1, H2)
    - seed_class: Classification (R1, R2, C1, etc.)
    - quantity: Amount in kg
    - origin: Source equipment identifier for traceability
    
    This is the fundamental unit of material flow in the simulation.
    """

    def __init__(self, hybrid: str, seed_class: str, quantity: float, origin: str = None):
        """
        Initialize a seed batch.
        
        Args:
            hybrid: Hybrid identifier (e.g., 'H1', 'H2')
            seed_class: Seed classification (e.g., 'R1', 'C2', 'R3C')
            quantity: Amount in kilograms
            origin: Source equipment name for traceability
        """
        self.hibrido = hybrid
        self.classe = seed_class
        self.quantidade = quantity  # in kg
        self.origem = origin

    def __repr__(self):
        return f"SeedBatch(hybrid={self.hibrido}, class={self.classe}, qty={self.quantidade})"


# Alias for backward compatibility
LoteSementes = SeedBatch


class EquipmentBase:
    """
    Base class for all equipment that stores/receives seeds.
    
    Manages:
    - Total capacity
    - Current inventory (by hybrid and class)
    - Occupancy status
    - State logging
    
    Subclasses: ThreshingSilo, BufferSilo, SAM, GravityTable, SSP
    """
    
    def __init__(self, name: str, capacity: float):
        """
        Initialize base equipment.
        
        Args:
            name: Equipment identifier
            capacity: Maximum storage capacity in kg
        """
        self.nome = name
        self.capacidade_total = capacity
        self.inventario = {}  # {(hybrid, class): quantity_kg}
        self.ocupado = False
        self.status = False   # Active/transferring status
        self.log_paradas = 0  # Count of stop events

    @property
    def quantidade_atual(self) -> float:
        """Calculate total inventory quantity in kg."""
        return sum(self.inventario.values())

    @property
    def percentual_ocupacao(self) -> float:
        """Calculate current occupancy as percentage (0.0 to 1.0)."""
        if self.capacidade_total == 0:
            return 0.0
        return self.quantidade_atual / self.capacidade_total
    
    def pode_armazenar(self, batch: SeedBatch) -> bool:
        """
        Check if equipment can store the given batch.
        
        Default behavior only checks capacity. Subclasses may add
        additional constraints (e.g., SSP cannot mix hybrids).
        
        Args:
            batch: SeedBatch to potentially store
            
        Returns:
            True if batch can be stored, False otherwise
        """
        return (self.quantidade_atual + batch.quantidade) <= self.capacidade_total

    def armazena_lote(self, batch: SeedBatch) -> bool:
        """
        Attempt to store a batch in the equipment inventory.
        
        Args:
            batch: SeedBatch to store
            
        Returns:
            True if stored successfully, False if insufficient capacity
        """
        if self.pode_armazenar(batch):
            key = (batch.hibrido, batch.classe)
            if key not in self.inventario:
                self.inventario[key] = 0
            self.inventario[key] += batch.quantidade
            return True
        return False

    def retira_lote(self, batch: SeedBatch) -> bool:
        """
        Remove a batch quantity from equipment inventory.
        
        Args:
            batch: SeedBatch specifying hybrid, class, and quantity to remove
            
        Returns:
            True if removed successfully, False if insufficient quantity
        """
        key = (batch.hibrido, batch.classe)
        if key in self.inventario and self.inventario[key] >= batch.quantidade:
            self.inventario[key] -= batch.quantidade
            # Clean up empty entries
            if self.inventario[key] <= 0:
                del self.inventario[key]
            return True
        return False

    def capacidade_restante(self) -> float:
        """Calculate remaining available capacity in kg."""
        return self.capacidade_total - self.quantidade_atual
    
    def registrar_log(self, data_list: list, timestamp: int):
        """
        Record current equipment state to an external log list.
        
        Creates a snapshot of all equipment attributes for later analysis.
        
        Args:
            data_list: List to append the state record to
            timestamp: Current simulation time step
        """
        # Create base record with timestamp
        record = {"t": timestamp}
        
        # Add all object attributes
        attributes = vars(self)
        for key, value in attributes.items():
            # Deep copy collections to avoid reference issues
            if isinstance(value, dict):
                record[key] = value.copy()
            elif isinstance(value, set):
                record[key] = value.copy()
            elif isinstance(value, list):
                record[key] = value.copy()
            else:
                record[key] = value
        
        data_list.append(record)

