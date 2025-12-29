"""
Seed Classification Tower Simulator
Process Controller

This module contains the main process logic and allocation algorithms:
- Silo selection algorithms
- SAM-to-Table allocation
- Table-to-SSP allocation
- Process state management

The allocation algorithms are critical for preventing SAM overflow
and maximizing throughput.

Author: Bruno
"""

import sys
sys.path.append("../..")
from config.settings import *
from src.models.equipment_base import LoteSementes


class Processo:
    """
    Process Controller - Manages the overall flow and allocation decisions.
    
    Responsible for:
    - Selecting which silos to process
    - Allocating tables to SAMs (critical for preventing overflow)
    - Allocating SSPs to tables
    - Tracking process status
    """
    
    def __init__(self):
        """Initialize process controller with default states."""
        self.status_debulha_pulmao = None
        self.silo_debulha_ativo = None
        self.silo_pulmao_ativo = None
        self.status_classificacao = None
        self.status_mesa = None
        self.status_ssp = None
        self.status_final = None
        self.indice_silo_debulha_atual = None
        self.indice_silo_pulmao_atual_enchimento = None

    def definir_silo(self, threshing_silos: list, current_index: int = None):
        """
        Select which threshing silo to process.
        
        Algorithm:
        1. If no current silo, find first with quantity > 0
        2. If current silo is empty, advance to next available
        3. Otherwise, keep current silo
        
        Args:
            threshing_silos: List of threshing silo objects
            current_index: Index of currently active silo
            
        Returns:
            tuple: (selected_silo, index) or (None, None) if none available
        """
        # If no current silo or current is empty, find next available
        if current_index is None or threshing_silos[current_index].quantidade_atual <= 0:
            start = 0 if current_index is None else current_index + 1
            
            # Search through all silos (circular)
            for i in range(len(threshing_silos)):
                index = (start + i) % len(threshing_silos)
                if threshing_silos[index].quantidade_atual > 0:
                    self.indice_silo_debulha_atual = index
                    self.silo_debulha_ativo = threshing_silos[index]
                    return threshing_silos[index], index
            
            # No silo with material available
            self.indice_silo_debulha_atual = None
            self.silo_debulha_ativo = None
            return None, None
        else:
            # Current silo still has material
            self.indice_silo_debulha_atual = current_index
            self.silo_debulha_ativo = threshing_silos[current_index]
            return threshing_silos[current_index], current_index

    def definir_mesa_para_cada_SAM_bruno(self, tables: dict, sams: dict):
        """
        Priority-based SAM-to-Table allocation algorithm.
        
        CRITICAL ALGORITHM for preventing SAM overflow.
        
        Strategy:
        1. First assign exclusive tables (tables only one SAM can use)
        2. Then assign remaining tables by SAM priority
        
        Priority is based on distribution percentage and occupancy level.
        
        Args:
            tables: Dictionary of GravityTable objects
            sams: Dictionary of SAM objects
            
        Returns:
            tuple: (available_tables, ordered_sams, assignments, scores)
        """
        # Sort SAMs by distribution priority (descending)
        sam_ordered = dict(sorted(
            DISTRIBUICAO_PADRAO.items(), 
            key=lambda x: x[1], 
            reverse=True
        ))
        
        assigned_tables = set()
        
        # Phase 1: Assign exclusive tables (only one SAM can use them)
        for sam_name, _ in sam_ordered.items():
            if sam_name in sams:
                sam = sams[sam_name]
                
                for table_name in sam.mesas_permitidas:
                    # Check if table is exclusive to this SAM
                    is_exclusive = True
                    for other_sam in sams.values():
                        if other_sam.nome != sam_name and table_name in other_sam.mesas_permitidas:
                            is_exclusive = False
                            break
                    
                    if is_exclusive and table_name not in assigned_tables:
                        sam.mesa_destino = table_name
                        tables[table_name].SAM_origem_atual = sam_name
                        assigned_tables.add(table_name)
                        break
        
        # Phase 2: Assign remaining tables by priority
        for sam_name, _ in sam_ordered.items():
            if sam_name in sams and sams[sam_name].mesa_destino is None:
                sam = sams[sam_name]
                
                for table_name in sam.mesas_permitidas:
                    if table_name not in assigned_tables:
                        if tables[table_name].SAM_origem_atual is None:
                            sam.mesa_destino = table_name
                            tables[table_name].SAM_origem_atual = sam_name
                            assigned_tables.add(table_name)
                            break
        
        # Build return data
        available_tables = [t for t in tables.keys() if t not in assigned_tables]
        selected_pairs = [
            (sam.nome, sam.mesa_destino) 
            for sam in sams.values() 
            if sam.mesa_destino is not None
        ]
        
        # Calculate combined scores (priority + occupancy)
        sam_scores = {
            name: priority + (sams[name].percentual_ocupacao * 100)
            for name, priority in sam_ordered.items()
            if name in sams
        }
        
        return available_tables, sam_ordered, selected_pairs, sam_scores

    def definir_mesa_para_cada_SAM(self, tables: dict, sams: dict):
        """
        Alternative SAM-to-Table allocation algorithm (occupancy-weighted).
        
        This algorithm prioritizes SAMs with higher fill levels to prevent
        overflow, while also considering distribution percentages.
        
        Args:
            tables: Dictionary of GravityTable objects
            sams: Dictionary of SAM objects
            
        Returns:
            dict: {sam_name: table_name} mapping
        """
        
        def is_table_compatible(table, sam_obj, sam_name) -> bool:
            """Check if table can receive from this SAM without mixing."""
            if table.quantidade_atual == 0:
                return True  # Empty table accepts anything

            if table.SAM_origem_atual is not None and table.SAM_origem_atual != sam_name:
                return False

            # Check hybrid/class consistency
            hybrid_table, class_table = next(iter(table.inventario.keys()))

            for (h_sam, c_sam), _ in sam_obj.inventario.items():
                if h_sam != hybrid_table or c_sam != class_table:
                    return False
            
            return True

        # Build priority list: SAMs with material, weighted by occupancy
        sam_priority_list = []
        
        for sam_name, sam in sams.items():
            fill_level = sam.percentual_ocupacao
            dist_perc = sam.get_distribuicao_classes()
            
            if sam.quantidade_atual > 0:
                # Weight: 90% occupancy + 10% distribution
                score = 0.9 * fill_level + 0.1 * dist_perc
                sam_priority_list.append((sam_name, sam, score))
            else:
                score = 0.1 * dist_perc
                sam_priority_list.append((sam_name, sam, score))

        sam_priority_list.sort(key=lambda x: x[2], reverse=True)

        # Allocate tables
        allocation = {}
        tables_in_use = {}
        
        # Track current table assignments
        for table_name, table_obj in tables.items():
            if table_obj.SAM_origem_atual is not None:
                tables_in_use[table_name] = table_obj.SAM_origem_atual

        for sam_name, sam_obj, sam_score in sam_priority_list:
            allocation[sam_name] = None
            
            # Check if SAM already has an active table
            for table_name, current_sam in tables_in_use.items():
                if current_sam == sam_name and table_name in sam_obj.mesas_permitidas:
                    table_obj = tables[table_name]
                    if table_obj.capacidade_restante() > 0:
                        allocation[sam_name] = table_name
                        break
            
            if allocation[sam_name] is not None:
                continue
                
            # Find new available table
            candidates = []
            for table_name in sam_obj.mesas_permitidas:
                table_obj = tables.get(table_name)
                if not table_obj:
                    continue
                    
                if table_obj.quantidade_atual == 0:
                    candidates.append((table_name, table_obj, 3.0))
                elif table_obj.SAM_origem_atual == sam_name:
                    free_pct = table_obj.capacidade_restante() / table_obj.capacidade_total
                    candidates.append((table_name, table_obj, 4.0 * free_pct))
                elif table_obj.SAM_origem_atual is None and is_table_compatible(table_obj, sam_obj, sam_name):
                    free_pct = table_obj.capacidade_restante() / table_obj.capacidade_total
                    candidates.append((table_name, table_obj, 2.0 * free_pct))
            
            if candidates:
                candidates.sort(key=lambda x: x[2], reverse=True)
                allocation[sam_name] = candidates[0][0]
                tables_in_use[candidates[0][0]] = sam_name
                continue
                
            # Critical SAM (>80% full): try to "steal" a table from lower-priority SAM
            if sam_score > 0.8:
                best_score = -1
                best_table = None
                
                for table_name in sam_obj.mesas_permitidas:
                    table_obj = tables.get(table_name)
                    if not table_obj or table_obj.quantidade_atual >= table_obj.capacidade_total:
                        continue
                        
                    if table_obj.SAM_origem_atual and table_obj.SAM_origem_atual != sam_name:
                        current_sam = sams.get(table_obj.SAM_origem_atual)
                        
                        if current_sam:
                            current_occ = current_sam.percentual_ocupacao
                            # Only steal if current SAM is 30% less occupied
                            if current_occ < (sam_obj.percentual_ocupacao - 0.3):
                                score = (sam_obj.percentual_ocupacao - current_occ) * 5
                                score += table_obj.capacidade_restante() / table_obj.capacidade_total
                                
                                if score > best_score:
                                    best_score = score
                                    best_table = table_name
                
                if best_table and best_score > 0:
                    allocation[sam_name] = best_table
                    table_obj = tables[best_table]
                    table_obj.SAM_origem_atual = sam_name
                    tables_in_use[best_table] = sam_name

        # Update table assignments
        for sam_name, table_name in allocation.items():
            if table_name:
                tables[table_name].SAM_origem_atual = sam_name
                
        return allocation

    def definir_SSP_para_cada_MG(self, tables: dict, ssps: dict):
        """
        Allocate SSPs to gravity tables.
        
        Strategy:
        1. Try to maintain current SSP if still compatible and has capacity
        2. Otherwise, find new compatible SSP from allowed list
        
        Args:
            tables: Dictionary of GravityTable objects
            ssps: Dictionary of SSP objects
            
        Returns:
            dict: {table_name: ssp_name} mapping
        """
        allocation = {}
        
        for table_name, table_obj in tables.items():
            # Create test batch to check compatibility
            test_batch = LoteSementes(
                table_obj.hibrido_atual, 
                table_obj.classe_atual, 
                1, 
                origem=table_name
            )
            
            # Try to keep current SSP
            current_ssp = ssps.get(table_obj.SSP_destino)
            if (current_ssp 
                and current_ssp.capacidade_restante() > 0
                and current_ssp.pode_armazenar(test_batch)):
                allocation[table_name] = table_obj.SSP_destino
                continue

            # Find new SSP from allowed list
            for ssp_name in LISTA_MESA_GRAVIDADE[table_name]["silos_permitidos"]:
                ssp_obj = ssps.get(ssp_name)
                if (ssp_obj 
                    and ssp_obj.capacidade_restante() > 0
                    and ssp_obj.pode_armazenar(test_batch)):
                    # Release old SSP
                    if current_ssp:
                        current_ssp.status = False
                    # Assign new
                    ssp_obj.mesa_origem = table_name
                    ssp_obj.status = True
                    table_obj.SSP_destino = ssp_name
                    allocation[table_name] = ssp_name
                    break
            else:
                # No SSP available
                table_obj.SSP_destino = None
                allocation[table_name] = None

        return allocation

    def definir_silo_pulmao_encher(self, buffer_silos: list, current_index: int = None):
        """
        Select which buffer silo to fill.
        
        Similar to threshing silo selection but checks for available capacity.
        
        Args:
            buffer_silos: List of buffer silo objects
            current_index: Index of currently filling silo
            
        Returns:
            tuple: (selected_silo, index) or (None, None)
        """
        # If no current or current is full, find next available
        if (current_index is None or 
            buffer_silos[current_index].quantidade_atual >= buffer_silos[current_index].capacidade_total):
            
            start = 0 if current_index is None else current_index + 1
            
            for i in range(len(buffer_silos)):
                index = (start + i) % len(buffer_silos)
                if buffer_silos[index].quantidade_atual < buffer_silos[index].capacidade_total:
                    self.indice_silo_pulmao_atual_enchimento = index
                    self.silo_pulmao_ativo_enchimento = buffer_silos[index]
                    return buffer_silos[index], index
            
            self.indice_silo_pulmao_atual_enchimento = None
            self.silo_pulmao_ativo_enchimento = None
            return None, None
        else:
            self.indice_silo_pulmao_atual_enchimento = current_index
            self.silo_pulmao_ativo_enchimento = buffer_silos[current_index]
            return buffer_silos[current_index], current_index

    def verificar_nivel_SAMs(self, sams: dict):
        """
        Check if any SAM is at critical level (≥95%).
        
        CRITICAL CHECK: If any SAM reaches 100%, the process stops.
        
        Args:
            sams: Dictionary of SAM objects
            
        Returns:
            dict of occupancy levels if any is critical, False otherwise
        """
        for sam in sams.values():
            if sam.percentual_ocupacao >= 0.95:
                levels = {
                    sam_name: sam.percentual_ocupacao 
                    for sam_name, sam in sams.items()
                }
                # Sort by occupancy (highest first)
                return dict(sorted(levels.items(), key=lambda x: x[1], reverse=True))
        return False

