"""
Seed Classification Tower Simulator
Main Simulation Script

This is the main entry point for the simulation. It runs a discrete-time
simulation of the seed classification process, tracking all equipment
states and generating output data for analysis.

Key Features:
- Hybrid change detection with cleaning cycles
- Smart SAM-to-Table allocation to prevent overflow
- Real-time logging of all equipment states
- CSV output for data analysis

Usage:
    python src/main.py

Author: Bruno
"""

import sys
sys.path.append("..")

import pandas as pd
from config.settings import *
from src.simulation_initializer import iniciar_simulacao
from src.utils.helpers import get_menor_capacidade_disponivel, salvar_csv_forcado


def run_simulation():
    """
    Execute the main simulation loop.
    
    Simulates the complete seed classification process from threshing
    silos through to final storage. Handles hybrid changes, cleaning
    cycles, and equipment allocation.
    """
    
    # =========================================================================
    # INITIALIZATION
    # =========================================================================
    print("=" * 60)
    print("SEED CLASSIFICATION TOWER SIMULATOR")
    print("=" * 60)
    print("Initializing simulation environment...")
    
    environment = iniciar_simulacao()
    
    silos_debulha = environment["silos_debulha"]
    silos_pulmao = environment["silos_pulmao"]
    silos_antes_mesa = environment["silos_antes_mesa"]
    mesas = environment["mesas"]
    ssps = environment["ssps"]
    processo = environment["processo"]
    
    print(f"  - {len(silos_debulha)} threshing silos")
    print(f"  - {len(silos_pulmao)} buffer silos")
    print(f"  - {len(silos_antes_mesa)} SAMs")
    print(f"  - {len(mesas)} gravity tables")
    print(f"  - {len(ssps)} SSPs")
    print(f"Simulation time: {MINUTOS_SIMULACAO} minutes")
    print("=" * 60)
    
    # Initialize simulation time and variables
    t = 0
    silo_pulmao = None
    silo_debulha = None
    
    # Data collection lists
    dados_silo_debulha = []
    dados_silo_pulmao = []
    dados_silos_antes_mesa = []
    dados_mesas = []
    dados_ssps = []
    dados_trocas_mesas = []
    
    # =========================================================================
    # INITIAL STATE LOGGING (t=0)
    # =========================================================================
    for silo in silos_debulha.values():
        silo.registrar_log(dados_silo_debulha, t)
    for silo in silos_pulmao.values():
        silo.registrar_log(dados_silo_pulmao, t)
    for sam in silos_antes_mesa.values():
        sam.registrar_log(dados_silos_antes_mesa, t)
    for mesa in mesas.values():
        mesa.registrar_log(dados_mesas, t)
    for ssp in ssps.values():
        ssp.registrar_log(dados_ssps, t)
    
    # =========================================================================
    # CLEANING MODE STATE
    # =========================================================================
    # When switching hybrids, we enter "cleaning mode" where SAMs and tables
    # must be emptied before the new hybrid can begin processing.
    
    t = 1
    cleaning_mode = False
    pending_silo_index = None
    
    # =========================================================================
    # MAIN SIMULATION LOOP
    # =========================================================================
    print("\nStarting simulation...")
    
    while t < MINUTOS_SIMULACAO:
        
        # Progress indicator every 500 minutes
        if t % 500 == 0:
            print(f"  t={t}/{MINUTOS_SIMULACAO} ({100*t/MINUTOS_SIMULACAO:.1f}%)")
        
        # =====================================================================
        # STEP 0: Handle Cleaning Mode
        # =====================================================================
        if cleaning_mode:
            # Keep current silo until cleaning is complete
            silo_debulha = silos_debulha[processo.indice_silo_debulha_atual]
        else:
            # =====================================================================
            # STEP 1: Select Active Threshing Silo
            # =====================================================================
            silo_debulha, idx = processo.definir_silo(
                list(silos_debulha.values()),
                processo.indice_silo_debulha_atual
            )

            # Check if current silo is exhausted
            if silo_debulha is None or silo_debulha.quantidade_atual <= 0:
                # Find next available silo
                next_silo, next_idx = processo.definir_silo(
                    list(silos_debulha.values()),
                    processo.indice_silo_debulha_atual
                )

                if next_silo:
                    current_hybrid = silos_debulha[processo.indice_silo_debulha_atual].hibrido
                    
                    # Check if hybrid is changing
                    if next_silo.hibrido != current_hybrid:
                        cleaning_mode = True
                        pending_silo_index = next_idx
                        print(f"=== CLEANING MODE ACTIVATED (hybrid change: "
                              f"{current_hybrid} -> {next_silo.hibrido}) at t={t} ===")
                    else:
                        # Same hybrid, continue without cleaning
                        silo_debulha, idx = next_silo, next_idx

            # Check if cleaning is complete
            if cleaning_mode:
                all_sams_empty = all(
                    sam.quantidade_atual == 0 
                    for sam in silos_antes_mesa.values()
                )
                all_tables_empty = all(
                    mesa.quantidade_atual == 0 
                    for mesa in mesas.values()
                )

                if all_sams_empty and all_tables_empty:
                    cleaning_mode = False
                    processo.indice_silo_debulha_atual = pending_silo_index
                    silo_debulha = silos_debulha[pending_silo_index]
                    print(f"=== CLEANING COMPLETE, starting silo {silo_debulha.nome} "
                          f"(hybrid {silo_debulha.hibrido}) at t={t} ===")
                else:
                    # Still cleaning - log state and continue
                    for s in silos_debulha.values(): 
                        s.registrar_log(dados_silo_debulha, t)
                    for p in silos_pulmao.values(): 
                        p.registrar_log(dados_silo_pulmao, t)
                    for m in mesas.values(): 
                        m.registrar_log(dados_mesas, t)
                    for s in silos_antes_mesa.values(): 
                        s.registrar_log(dados_silos_antes_mesa, t)
                    for s in ssps.values(): 
                        s.registrar_log(dados_ssps, t)
                    t += 1
                    continue

        # =====================================================================
        # STEP 2: Transfer from Threshing Silo to Buffer Silo
        # =====================================================================
        if not cleaning_mode and silo_debulha is not None:
            silo_debulha, active_idx = processo.definir_silo(
                list(silos_debulha.values()), 
                processo.indice_silo_debulha_atual
            )
            
            silo_pulmao, buffer_idx = processo.definir_silo_pulmao_encher(
                list(silos_pulmao.values()), 
                processo.indice_silo_pulmao_atual_enchimento
            )
            
            if silo_pulmao is not None:
                qty_transferred = silo_debulha.extrair_para_silo_pulmao(
                    silo_pulmao, 
                    TAXA_ESCOAMENTO_DEBULHA, 
                    1  # 1 minute time step
                )
                
                if qty_transferred > 0:
                    silo_debulha.status = True
                    silo_pulmao.status = True
                else:
                    silo_debulha.status = False
                    silo_pulmao.status = False

        # =====================================================================
        # STEP 3: Distribute from Buffer Silo to SAMs
        # =====================================================================
        if silo_pulmao is not None:
            min_capacity, min_silo = get_menor_capacidade_disponivel(silos_antes_mesa)
            any_sam_full = any(
                sam.percentual_ocupacao >= 0.90 
                for sam in silos_antes_mesa.values()
            )

            for sam_name, sam in silos_antes_mesa.items():
                # Only send if there's capacity and no SAM is critical
                if min_capacity > 0 and not any_sam_full:
                    batch_transferred = silo_pulmao.enviar_para_proxima_etapa(
                        sam,
                        TAXA_ESCOAMENTO_SILO_PULMAO,
                        1
                    )

                    if batch_transferred > 0:
                        sam.status = True
                        silo_pulmao.status = True
                    else:
                        sam.status = False
                        silo_pulmao.status = False

        # =====================================================================
        # STEP 4: Allocate Tables to SAMs
        # =====================================================================
        available_tables, ordered_sams, selected_tables, sam_scores = \
            processo.definir_mesa_para_cada_SAM_bruno(mesas, silos_antes_mesa)

        # =====================================================================
        # STEP 5: Handle Critical SAMs (Reallocation)
        # =====================================================================
        for sam_name, sam_obj in silos_antes_mesa.items():
            if sam_obj.percentual_ocupacao >= 0.90 and sam_obj.mesa_destino is None:
                # Try to steal a table from a less critical SAM
                lowest_occupancy = 1.0
                table_to_steal = None
                sam_to_deallocate = None

                for table_name in sam_obj.mesas_permitidas:
                    table = mesas[table_name]
                    if table.SAM_origem_atual and table.SAM_origem_atual != sam_name:
                        owner_sam = silos_antes_mesa[table.SAM_origem_atual]
                        if owner_sam.percentual_ocupacao < lowest_occupancy:
                            lowest_occupancy = owner_sam.percentual_ocupacao
                            table_to_steal = table
                            sam_to_deallocate = owner_sam

                if table_to_steal and sam_to_deallocate:
                    # Record the swap event
                    dados_trocas_mesas.append({
                        "t": t,
                        "mesa": table_to_steal.nome,
                        "sam_anterior": sam_to_deallocate.nome,
                        "sam_novo": sam_name,
                        "ocupacao_anterior": sam_to_deallocate.percentual_ocupacao,
                        "ocupacao_nova": sam_obj.percentual_ocupacao
                    })
                    
                    # Execute the swap
                    sam_to_deallocate.mesa_destino = None
                    table_to_steal.SAM_origem_atual = None
                    table_to_steal.limpar_mesa()
                    sam_obj.mesa_destino = table_to_steal.nome
                    table_to_steal.SAM_origem_atual = sam_name

        # =====================================================================
        # STEP 6: Transfer from SAMs to Tables
        # =====================================================================
        for sam_name, sam in silos_antes_mesa.items():
            assigned_table = sam.mesa_destino
            if assigned_table:
                table = mesas[assigned_table]
                
                # Check if table is still cleaning
                if table.tempo_restante_limpeza > 0:
                    table.tempo_restante_limpeza -= 1
                    continue
                    
                sam.enviar_para_mesa(table, TAXA_ESCOAMENTO_SAM, 1)

        # =====================================================================
        # STEP 7: Allocate SSPs to Tables
        # =====================================================================
        table_ssp_map = processo.definir_SSP_para_cada_MG(mesas, ssps)
        
        # =====================================================================
        # STEP 8: Transfer from Tables to SSPs
        # =====================================================================
        for table_name, table_obj in mesas.items():
            if table_obj.quantidade_atual > 0:
                assigned_ssp = table_ssp_map.get(table_name, None)
                if assigned_ssp:
                    ssp_obj = ssps[assigned_ssp]
                    table_obj.SSP_destino = assigned_ssp
                    
                    qty_sent = table_obj.processar_e_enviar_ssp(
                        ssp_obj, 
                        TAXA_ESCOAMENTO_MESA_GRAVIDADE, 
                        1
                    )
                    table_obj.lote_transferido += qty_sent
                else:
                    table_obj.SSP_destino = None
            else:
                table_obj.SSP_destino = None

        # =====================================================================
        # STEP 9: Final Cleaning Check
        # =====================================================================
        if cleaning_mode:
            all_sams_empty = all(
                sam.quantidade_atual == 0 
                for sam in silos_antes_mesa.values()
            )
            all_tables_empty = all(
                mesa.quantidade_atual == 0 
                for mesa in mesas.values()
            )
            
            if all_sams_empty and all_tables_empty:
                cleaning_mode = False
                processo.indice_silo_debulha_atual = pending_silo_index
                print(f"=== Cleaning complete at t={t}; "
                      f"advancing to silo {pending_silo_index} ===")

        # =====================================================================
        # STEP 10: Log All Equipment States
        # =====================================================================
        for s in silos_debulha.values():
            s.registrar_log(dados_silo_debulha, t)
        for p in silos_pulmao.values():
            p.registrar_log(dados_silo_pulmao, t)
        for m in mesas.values():
            m.registrar_log(dados_mesas, t)
        for s in silos_antes_mesa.values():
            s.registrar_log(dados_silos_antes_mesa, t)
        for s in ssps.values():
            s.registrar_log(dados_ssps, t)

        # Advance time
        t += 1

    # =========================================================================
    # SIMULATION COMPLETE - EXPORT DATA
    # =========================================================================
    print("\n" + "=" * 60)
    print("SIMULATION COMPLETE")
    print("=" * 60)
    print("Exporting data to CSV files...")
    
    df_silo_debulha = pd.DataFrame(dados_silo_debulha)
    df_silo_pulmao = pd.DataFrame(dados_silo_pulmao)
    df_silos_antes_mesa = pd.DataFrame(dados_silos_antes_mesa)
    df_mesas = pd.DataFrame(dados_mesas)
    df_ssps = pd.DataFrame(dados_ssps)
    df_trocas = pd.DataFrame(dados_trocas_mesas)
    
    # Save to data/output directory
    import os
    output_dir = os.path.join(os.path.dirname(__file__), "..", "data", "output")
    os.makedirs(output_dir, exist_ok=True)
    
    salvar_csv_forcado(df_silo_debulha, os.path.join(output_dir, "dados_silo_debulha.csv"))
    salvar_csv_forcado(df_silo_pulmao, os.path.join(output_dir, "dados_silo_pulmao.csv"))
    salvar_csv_forcado(df_silos_antes_mesa, os.path.join(output_dir, "dados_silos_antes_mesa.csv"))
    salvar_csv_forcado(df_mesas, os.path.join(output_dir, "mesas.csv"))
    salvar_csv_forcado(df_ssps, os.path.join(output_dir, "ssps.csv"))
    salvar_csv_forcado(df_trocas, os.path.join(output_dir, "trocas_mesas.csv"))
    
    print(f"\nFiles saved to: {output_dir}")
    print("  - dados_silo_debulha.csv")
    print("  - dados_silo_pulmao.csv")
    print("  - dados_silos_antes_mesa.csv")
    print("  - mesas.csv")
    print("  - ssps.csv")
    print("  - trocas_mesas.csv")
    print("=" * 60)


if __name__ == "__main__":
    run_simulation()

