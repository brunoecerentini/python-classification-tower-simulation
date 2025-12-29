"""
Seed Classification Tower Simulator
Equipment Classes

This module defines specific equipment classes for the seed classification process:
- ThreshingSilo (SiloDebulha): Large storage silos at process start
- BufferSilo (SiloPulmao): Intermediate buffer silos
- SAM (SiloAntesMesa): Pre-gravity table silos
- GravityTable (MesaGravitacional): Separation equipment
- SSP (SiloFinalSSP): Final storage silos

Author: Bruno
"""

import sys
sys.path.append("../..")
from config.settings import *
from src.models.equipment_base import EquipmentBase, SeedBatch, LoteSementes


class SiloDebulha(EquipmentBase):
    """
    Threshing Silo - Stores large quantities of seeds at process start.
    
    Characteristics:
    - Single hybrid type per silo (no mixing allowed)
    - Default capacity: 150 tons
    - Feeds buffer silos at defined flow rate
    - Contains unclassified seeds (class = UNDEFINED)
    
    These are the largest silos in the plant and serve as the main
    buffer for the entire process.
    """

    def __init__(self, name: str, capacity: float = CAPACIDADE_SILO_DEBULHA, hybrid: str = None):
        """
        Initialize a threshing silo.
        
        Args:
            name: Silo identifier (e.g., '2101', '2102')
            capacity: Maximum capacity in kg
            hybrid: Hybrid type stored in this silo
        """
        super().__init__(name, capacity)
        self.hibrido = hybrid
        self.lote_transferido = 0
        self.silo_pulmao_destino = None

    def extrair_para_silo_pulmao(self, destination, quantity: float, time: int) -> float:
        """
        Extract seeds from this silo to a buffer silo.
        
        Respects the flow rate TAXA_ESCOAMENTO_DEBULHA and checks both
        source availability and destination capacity.
        
        Args:
            destination: Target BufferSilo object
            quantity: Desired quantity to transfer (kg)
            time: Time duration in minutes
            
        Returns:
            Actual quantity transferred in kg
        """
        flow_rate = TAXA_ESCOAMENTO_DEBULHA
        max_transfer = flow_rate * time
        transfer_qty = min(quantity, max_transfer)

        # Verify source has material
        if self.hibrido is None or self.quantidade_atual <= 0:
            return 0

        # Create batch for transfer (unclassified at this stage)
        key = (self.hibrido, "INDEFINIDO")
        available = self.inventario.get(key, 0)
        actual_transfer = min(available, transfer_qty, destination.capacidade_restante())

        if actual_transfer > 0:
            batch = LoteSementes(self.hibrido, "INDEFINIDO", actual_transfer, origem=self.nome)
            
            # Remove from source
            success = self.retira_lote(batch)

            if success:
                # Add to destination
                stored = destination.armazena_lote(batch)
                if not stored:
                    # Rollback if destination couldn't store
                    self.armazena_lote(batch)
                    return 0
                    
                # Update tracking
                destination.silo_debulha_origem = self.nome
                destination.lote_recebido = actual_transfer
                self.lote_transferido = actual_transfer
                return actual_transfer
                
        return 0


class SiloPulmao(EquipmentBase):
    """
    Buffer Silo - Intermediate storage between threshing and classification.
    
    Characteristics:
    - Receives seeds from threshing silos
    - Distributes to SAMs based on classification percentages
    - If full, upstream process must stop
    - Default capacity: 20 tons
    """

    def __init__(self, name: str, capacity: float):
        """
        Initialize a buffer silo.
        
        Args:
            name: Silo identifier (e.g., 'SB5006')
            capacity: Maximum capacity in kg
        """
        super().__init__(name, capacity)
        self.capacidade_total = capacity
        self.silo_debulha_origem = None
        self.lote_transferido = 0
        self.lote_recebido = 0

    def enviar_para_proxima_etapa(self, destination, quantity: float, time: int) -> float:
        """
        Send seeds to the next processing stage (SAM).
        
        Uses TAXA_ESCOAMENTO_SILO_PULMAO flow rate and applies the
        class distribution percentage from the destination SAM.
        
        Args:
            destination: Target SAM (SiloAntesMesa) object
            quantity: Base quantity to transfer (kg)
            time: Time duration in minutes
            
        Returns:
            Actual quantity transferred in kg
        """
        flow_rate = TAXA_ESCOAMENTO_SILO_PULMAO
        max_transfer = flow_rate * time
        transfer_qty = min(quantity, max_transfer, self.quantidade_atual)
        
        # Process each batch in inventory
        for key, qty in list(self.inventario.items()):
            if qty <= 0:
                continue
                
            actual_transfer = transfer_qty
            if actual_transfer > 0:
                # Apply distribution percentage for this class
                actual_transfer = actual_transfer * destination.get_distribuicao_classes()
                
                # Create withdrawal and deposit batches
                batch_withdraw = LoteSementes(key[0], key[1], actual_transfer, origem=self.nome)
                # When sending to SAM, the class becomes the SAM name
                batch_deposit = LoteSementes(key[0], destination.nome, actual_transfer, origem=self.nome)
                
                self.retira_lote(batch_withdraw)
                stored = destination.armazena_lote(batch_deposit)
                
                if not stored:
                    # Rollback if destination couldn't store
                    self.armazena_lote(batch_withdraw)
                    actual_transfer = 0
                    
                self.lote_transferido += actual_transfer
                destination.Silo_pulmao_origem = self.nome
                destination.lote_recebido = actual_transfer
                return actual_transfer
                
        return 0


class SiloAntesMesa(EquipmentBase):
    """
    SAM (Silo Antes Mesa) - Pre-gravity table buffer silo.
    
    CRITICAL COMPONENT: If any SAM reaches 100% capacity, 
    the ENTIRE classification process must stop.
    
    Characteristics:
    - Stores already-classified seeds by hybrid and class
    - Connects to specific gravity tables (defined in config)
    - Must be monitored for occupancy to prevent process stoppage
    - Default capacity: 5 tons
    """

    def __init__(self, name: str, capacity: float = CAPACIDADE_SAM, 
                 allowed_classes: list = None, allowed_tables: list = None):
        """
        Initialize a SAM silo.
        
        Args:
            name: SAM identifier (e.g., 'R1', 'C2', 'R3C')
            capacity: Maximum capacity in kg
            allowed_classes: List of seed classes this SAM handles
            allowed_tables: List of table names this SAM can send to
        """
        super().__init__(name, capacity)
        self.classes_permitidas = allowed_classes or []
        self.mesas_permitidas = allowed_tables or []
        self.mesa_destino_atual = None
        self.lote_transferido = 0
        self.lote_recebido = 0
        self.mesa_destino = None
        self.Silo_pulmao_origem = None

    def adicionar_material(self, hybrid: str, seed_class: str, quantity: float) -> float:
        """
        Add material to the SAM with specified hybrid and class.
        
        Args:
            hybrid: Hybrid identifier
            seed_class: Seed classification
            quantity: Amount to add in kg
            
        Returns:
            Quantity actually added (may be less if capacity limited)
        """
        if quantity <= 0:
            return 0
            
        available_capacity = self.capacidade_restante()
        if available_capacity <= 0:
            return 0
            
        # Adjust quantity if exceeds available capacity
        final_qty = min(quantity, available_capacity)
        
        batch = LoteSementes(hybrid, seed_class, final_qty, origem="Pulmao")
        if self.armazena_lote(batch):
            return final_qty
        return 0

    def capacidade_restante(self) -> float:
        """Calculate remaining capacity in kg."""
        return self.capacidade_total - self.quantidade_atual

    def get_distribuicao_classes(self) -> float:
        """
        Get the distribution percentage for this SAM's class.
        
        Returns:
            Distribution percentage as decimal (0.0 to 1.0)
        """
        for class_name, percentage in DISTRIBUICAO_PADRAO.items():
            if class_name == self.nome:
                return percentage / 100
        return 0

    def definir_mesa_destino(self, tables_dict: dict):
        """
        Determine which gravity table to send material to.
        
        Selects an available table from the allowed list.
        
        Args:
            tables_dict: Dictionary of available GravityTable objects
            
        Returns:
            Selected table object or None if none available
        """
        for table_name, table_obj in tables_dict.items():
            if table_name in self.mesas_permitidas:
                # Check if table is empty and unassigned
                if table_obj.quantidade_atual == 0 and table_obj.SAM_origem_atual is None:
                    self.mesa_destino_atual = table_name
                    table_obj.SAM_origem_atual = self.nome
                    return table_obj
                # Or if table is processing from this SAM and has capacity
                elif (table_obj.quantidade_atual > 0 and 
                      table_obj.SAM_origem_atual == self.nome and
                      table_obj.quantidade_atual < table_obj.capacidade_total):
                    self.mesa_destino_atual = table_name
                    return table_obj
        return None

    def enviar_para_mesa(self, table, quantity: float, time: int) -> float:
        """
        Transfer material from this SAM to a gravity table.
        
        Args:
            table: Target GravityTable object
            quantity: Amount to transfer in kg
            time: Time duration in minutes
            
        Returns:
            Actual quantity transferred
        """
        actual_transfer = 0
        
        for key, inv_qty in list(self.inventario.items()):
            qty = quantity
            
            # Check if table already has this batch type
            if key in table.inventario.keys():
                actual_transfer = min(qty, inv_qty, table.capacidade_restante())
                if actual_transfer > 0:
                    batch = LoteSementes(key[0], key[1], actual_transfer, origem=self.nome)
            elif len(table.inventario.keys()) == 0:
                actual_transfer = min(qty, inv_qty, table.capacidade_restante())
                if actual_transfer > 0:
                    batch = LoteSementes(key[0], key[1], actual_transfer, origem=self.nome)
            
            if actual_transfer > 0:
                if table.pode_armazenar(batch):
                    self.retira_lote(batch)
                    self.lote_transferido += actual_transfer
                    table.armazena_lote(batch)
                    table.SAM_origem_atual = self.nome
                    table.definir_classe_atual()
                    
        return actual_transfer


class MesaGravitacional(EquipmentBase):
    """
    Gravity Table - Separates good product from rejects.
    
    BOTTLENECK: Tables serve multiple SAMs but cannot mix classes.
    Only one SAM can send to a table at any time.
    
    Characteristics:
    - Processes seeds and sends to SSPs
    - Requires cleaning cycle (3 min) when switching hybrids
    - Connected to specific SSPs based on physical layout
    - Default capacity: 5 tons
    """

    def __init__(self, name: str, capacity: float = CAPACIDADE_MESA_GRAVIDADE, 
                 allowed_ssps: list = None):
        """
        Initialize a gravity table.
        
        Args:
            name: Table identifier (e.g., 'MG1', 'MG2')
            capacity: Maximum holding capacity in kg
            allowed_ssps: List of SSP names this table can send to
        """
        super().__init__(name, capacity)
        self.ssps_permitidas = allowed_ssps or []
        self.tempo_limpeza = 3  # minutes for cleaning cycle
        self.SAM_origem_atual = None
        self.hibrido_atual = None
        self.tempo_restante_limpeza = 0
        self.SSP_destino = None
        self.lote_transferido = 0
        self.classe_atual = None
        self.inventario = {}
        
    def definir_classe_atual(self):
        """
        Determine current class based on inventory contents.
        
        Updates classe_atual and hibrido_atual based on what's
        currently being processed.
        """
        if len(self.inventario) > 0:
            key = next(iter(self.inventario))
            class_from_inv = key[1]
            
            # Handle SAM naming convention
            if "SAM_" in class_from_inv:
                parts = class_from_inv.split("_")
                if len(parts) > 1:
                    self.classe_atual = parts[-1]
                    if not self.classe_atual or len(self.classe_atual) == 0:
                        self.classe_atual = "R1"  # Default fallback
                else:
                    self.classe_atual = "R1"
            else:
                self.classe_atual = class_from_inv
                
            self.hibrido_atual = key[0]
        else:
            self.classe_atual = None
            self.hibrido_atual = None
            
    def pode_trocar_ssp(self, new_ssp, sam_score: float = None) -> bool:
        """
        Check if table can switch to a different SSP.
        
        Args:
            new_ssp: Proposed new SSP object
            sam_score: Priority score of requesting SAM (optional)
            
        Returns:
            True if switch is allowed
        """
        if not self.SSP_destino:
            return True

        if isinstance(self.SSP_destino, str):
            return True

        # Switch if current SSP is full
        if self.SSP_destino.quantidade_atual >= self.SSP_destino.capacidade_total:
            return True

        # Switch for high-priority SAM
        if sam_score and sam_score > 0.7:
            return True

        return False

    def processar_e_enviar_ssp(self, ssp, quantity: float, time: int) -> float:
        """
        Process and send material to an SSP (final storage).
        
        Args:
            ssp: Target SSP object
            quantity: Amount to process in kg
            time: Time duration in minutes
            
        Returns:
            Actual quantity transferred
        """
        self.definir_classe_atual()

        if not self.classe_atual:
            return 0

        flow_rate = TAXA_ESCOAMENTO_MESA_GRAVIDADE
        max_transfer = flow_rate * time
        transfer_qty = min(quantity, max_transfer)

        # Verify SSP can receive this hybrid/class
        test_batch = LoteSementes(self.hibrido_atual, self.classe_atual, 1)
        if not ssp.pode_armazenar(test_batch):
            return 0

        total_transferred = 0
        for key, qty in list(self.inventario.items()):
            if qty <= 0:
                continue

            remaining = transfer_qty - total_transferred
            if remaining <= 0:
                break

            actual = min(qty, remaining, ssp.capacidade_restante())
            if actual > 0:
                batch = LoteSementes(key[0], self.classe_atual, actual, origem=self.nome)
                self.retira_lote(batch)
                
                if ssp.armazena_lote(batch):
                    total_transferred += actual
                else:
                    # Rollback
                    self.armazena_lote(batch)

        return total_transferred

    def limpar_mesa(self):
        """
        Initiate cleaning cycle.
        
        Called when switching hybrids. Table must be empty first.
        Sets cleaning time countdown.
        """
        if self.quantidade_atual <= 0:
            self.tempo_restante_limpeza = self.tempo_limpeza
            self.hibrido_atual = None

    def pode_armazenar(self, batch: LoteSementes) -> bool:
        """
        Check if table can receive the batch (consistency check).
        
        Ensures no mixing of different hybrids/classes from different SAMs.
        
        Args:
            batch: SeedBatch to potentially store
            
        Returns:
            True if batch can be stored
        """
        # Check physical capacity
        if (self.quantidade_atual + batch.quantidade) > self.capacidade_total:
            return False
            
        # Empty table accepts anything
        if self.quantidade_atual == 0:
            return True
            
        # Non-empty table must match hybrid and class
        if len(self.inventario) > 0:
            current_key = next(iter(self.inventario.keys()))
            current_hybrid, current_class = current_key
            
            if batch.hibrido != current_hybrid or batch.classe != current_class:
                return False
            
            # Reject if from different SAM
            if batch.origem != self.SAM_origem_atual and self.SAM_origem_atual is not None:
                return False
            
        return True


class SiloFinalSSP(EquipmentBase):
    """
    SSP (Silo de Produto Selecionado) - Final storage for classified seeds.
    
    CRITICAL CONSTRAINT: Cannot mix hybrids or classes.
    Once a hybrid/class is stored, only that combination can be added.
    
    Characteristics:
    - Stores ready-for-packaging seeds
    - Each SSP is dedicated to one hybrid/class combination
    - Connected from specific gravity tables based on layout
    - Default capacity: 20 tons
    """

    def __init__(self, name: str, capacity: float = CAPACIDADE_SSP):
        """
        Initialize a final storage silo.
        
        Args:
            name: SSP identifier (e.g., 'SSP01', 'SSP32')
            capacity: Maximum capacity in kg
        """
        super().__init__(name, capacity)
        self.hibrido_armazenado = None
        self.classes_armazenadas = set()
        self.mesa_origem = None
        
    def pode_armazenar(self, batch: LoteSementes) -> bool:
        """
        Check if SSP can store the batch without mixing.
        
        Enforces the no-mixing constraint for hybrids and classes.
        
        Args:
            batch: SeedBatch to potentially store
            
        Returns:
            True if batch can be stored without contamination
        """
        # Check physical capacity
        if not super().pode_armazenar(batch):
            return False

        # Reject unclassified or SAM-named classes
        if batch.classe == "INDEFINIDO" or batch.classe.startswith("SAM_"):
            return False
            
        # Empty SSP can receive any valid batch
        if self.hibrido_armazenado is None:
            return True
            
        # Must match stored hybrid
        if batch.hibrido != self.hibrido_armazenado:
            return False
            
        # Must match stored class
        if len(self.classes_armazenadas) > 0:
            if batch.classe not in self.classes_armazenadas:
                return False
                
        return True

    def armazena_lote(self, batch: LoteSementes) -> bool:
        """
        Store a batch, updating tracked hybrid and class.
        
        Args:
            batch: SeedBatch to store
            
        Returns:
            True if stored successfully
        """
        if self.pode_armazenar(batch):
            if self.hibrido_armazenado is None:
                self.hibrido_armazenado = batch.hibrido
            self.classes_armazenadas.add(batch.classe)
            
            # Track source table
            if batch.origem and batch.origem.startswith('MG'):
                self.mesa_origem = batch.origem
                
            return super().armazena_lote(batch)
        return False

