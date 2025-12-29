"""
Seed Classification Tower Simulator
Utility Functions

This module contains helper functions used throughout the simulation:
- SAM capacity monitoring
- CSV file handling with Excel lock bypass
- Data export utilities

Author: Bruno
"""

import os
import time
import pandas as pd

# Optional Windows-specific import for Excel integration
try:
    import win32com.client
    _WIN32COM_AVAILABLE = True
except ImportError:
    _WIN32COM_AVAILABLE = False


def get_menor_capacidade_disponivel(sams: dict):
    """
    Find the SAM with the lowest available capacity.
    
    Used to monitor potential bottlenecks and prevent overflow.
    
    Args:
        sams: Dictionary of SAM objects
        
    Returns:
        tuple: (minimum_capacity_kg, silo_name)
    """
    min_capacity = float('inf')
    min_silo_name = None
    
    for silo_name, silo in sams.items():
        # Handle tuple edge case (from some allocation functions)
        if isinstance(silo, tuple):
            if len(silo) > 0 and hasattr(silo[0], 'capacidade_restante'):
                silo_obj = silo[0]
                sams[silo_name] = silo_obj  # Fix in original dict
            else:
                continue
        else:
            silo_obj = silo
            
        if hasattr(silo_obj, 'capacidade_restante'):
            remaining = silo_obj.capacidade_restante()
            if remaining < min_capacity:
                min_capacity = remaining
                min_silo_name = silo_name
    
    return min_capacity, min_silo_name


def _close_excel_locks(csv_filename: str):
    """
    Attempt to close Excel workbooks that might be locking the file.
    
    Windows-specific function that uses COM automation to close
    any Excel instance that has the file open.
    
    Args:
        csv_filename: Name of the CSV file to check
    """
    if not _WIN32COM_AVAILABLE:
        return

    try:
        excel = win32com.client.DispatchEx("Excel.Application")
        for wb in list(excel.Workbooks):
            try:
                if csv_filename.lower() in wb.FullName.lower():
                    wb.Close(SaveChanges=False)
            except Exception:
                continue
        excel.Quit()
    except Exception:
        pass


def salvar_csv_forcado(df: pd.DataFrame, filename: str, open_after_save: bool = True) -> bool:
    """
    Save DataFrame to CSV, handling potential Excel file locks.
    
    Process:
    1. Attempt to close any Excel instances holding the file
    2. Wait briefly for lock release
    3. Save the CSV
    4. Optionally open the file after saving
    
    Args:
        df: pandas DataFrame to save
        filename: Output filename
        open_after_save: Whether to open the file after saving
        
    Returns:
        True if successful, False otherwise
    """
    try:
        _close_excel_locks(filename)
        
        # Small delay to ensure lock is released
        time.sleep(0.2)
        
        df.to_csv(filename, index=False)
        
        if open_after_save:
            try:
                os.startfile(filename)
            except Exception:
                pass  # File saved successfully even if can't open
                
        return True
        
    except Exception as e:
        print(f"Error saving '{filename}': {e}")
        return False


def format_time_minutes(minutes: int) -> str:
    """
    Format minutes as hours:minutes string.
    
    Args:
        minutes: Total minutes
        
    Returns:
        Formatted string (e.g., "2:30" for 150 minutes)
    """
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours}:{mins:02d}"


def calculate_throughput(quantity: float, time_minutes: int) -> float:
    """
    Calculate throughput in kg/hour.
    
    Args:
        quantity: Total quantity processed in kg
        time_minutes: Time elapsed in minutes
        
    Returns:
        Throughput in kg/hour
    """
    if time_minutes <= 0:
        return 0.0
    return (quantity / time_minutes) * 60


def summarize_inventory(equipment_dict: dict) -> dict:
    """
    Create summary of all equipment inventories.
    
    Args:
        equipment_dict: Dictionary of equipment objects
        
    Returns:
        Dictionary with equipment names and their current quantities
    """
    summary = {}
    for name, equip in equipment_dict.items():
        summary[name] = {
            'quantidade_atual': equip.quantidade_atual,
            'percentual_ocupacao': equip.percentual_ocupacao,
            'capacidade_restante': equip.capacidade_restante()
        }
    return summary

