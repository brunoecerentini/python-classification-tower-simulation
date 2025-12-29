# Usage Examples

## Table of Contents

1. [Basic Usage](#basic-usage)
2. [Configuration Examples](#configuration-examples)
3. [Data Analysis Examples](#data-analysis-examples)
4. [Common Scenarios](#common-scenarios)
5. [Troubleshooting](#troubleshooting)

## Basic Usage

### Running Your First Simulation

```bash
# Navigate to project directory
cd seed-classification-simulator

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Run the simulation
python src/main.py
```

**Expected Output**:
```
============================================================
SEED CLASSIFICATION TOWER SIMULATOR
============================================================
Initializing simulation environment...
  - 48 threshing silos
  - 2 buffer silos
  - 14 SAMs
  - 8 gravity tables
  - 32 SSPs
Simulation time: 8000 minutes
============================================================

Starting simulation...
  t=500/8000 (6.2%)
  t=1000/8000 (12.5%)
  ...
  t=8000/8000 (100.0%)

============================================================
SIMULATION COMPLETE
============================================================
Exporting data to CSV files...

Files saved to: data/output
  - dados_silo_debulha.csv
  - dados_silo_pulmao.csv
  - dados_silos_antes_mesa.csv
  - mesas.csv
  - ssps.csv
  - trocas_mesas.csv
============================================================
```

## Configuration Examples

### Example 1: High-Throughput Scenario

Increase flow rates to test maximum capacity:

```python
# config/settings.py

# Increased flow rates
TAXA_ESCOAMENTO_DEBULHA = 150       # Was 100
TAXA_ESCOAMENTO_SILO_PULMAO = 135   # Was 90
TAXA_ESCOAMENTO_SAM = 120           # Was 80
TAXA_ESCOAMENTO_MESA_GRAVIDADE = 70 # Was 45

# Longer simulation to reach steady state
MINUTOS_SIMULACAO = 12000  # Was 8000
```

**Use Case**: Test if equipment can handle increased production demands.

### Example 2: Reduced Equipment Scenario

Test performance with fewer tables:

```python
# config/settings.py

# Comment out some tables to simulate maintenance
LISTA_MESA_GRAVIDADE = {
    "MG1": {"nome": "MG1", "numero": 1, "silos_permitidos": ["SSP11", "SSP10", ...]},
    "MG2": {"nome": "MG2", "numero": 2, "silos_permitidos": ["SSP01", "SSP02", ...]},
    # "MG3": Commented out - under maintenance
    "MG4": {"nome": "MG4", "numero": 4, "silos_permitidos": ["SSP01", "SSP02", ...]},
    # "MG5": Commented out - under maintenance
    # ... rest of tables
}
```

**Use Case**: Plan maintenance windows by testing impact of table downtime.

### Example 3: Small Capacity SAMs

Test bottleneck behavior:

```python
# config/settings.py

# Reduce SAM capacity to create bottleneck
CAPACIDADE_SAM = 2500  # Was 5000 (50% reduction)

# This will force more frequent table reallocation
```

**Use Case**: Understand system behavior under capacity constraints.

### Example 4: Quick Test Run

Fast simulation for development/testing:

```python
# config/settings.py

# Short simulation time
MINUTOS_SIMULACAO = 1000  # Was 8000

# Higher flow rates for faster state changes
TAXA_ESCOAMENTO_DEBULHA = 200
TAXA_ESCOAMENTO_SILO_PULMAO = 180
TAXA_ESCOAMENTO_SAM = 160
TAXA_ESCOAMENTO_MESA_GRAVIDADE = 90
```

## Data Analysis Examples

### Example 1: Plot SAM Occupancy Over Time

```python
import pandas as pd
import matplotlib.pyplot as plt

# Load SAM data
df_sams = pd.read_csv('data/output/dados_silos_antes_mesa.csv')

# Plot average occupancy
df_avg = df_sams.groupby('t')['percentual_ocupacao'].mean()
plt.figure(figsize=(12, 6))
plt.plot(df_avg.index, df_avg.values * 100)
plt.xlabel('Time (minutes)')
plt.ylabel('Average SAM Occupancy (%)')
plt.title('Average SAM Occupancy Over Time')
plt.grid(True, alpha=0.3)
plt.savefig('sam_occupancy_trend.png', dpi=300)
plt.show()
```

### Example 2: Identify Bottleneck SAMs

```python
import pandas as pd

# Load SAM data
df_sams = pd.read_csv('data/output/dados_silos_antes_mesa.csv')

# Calculate time spent above 80% for each SAM
high_occupancy = df_sams[df_sams['percentual_ocupacao'] > 0.80]
time_critical = high_occupancy.groupby('nome').size()
time_critical_pct = (time_critical / df_sams['t'].max()) * 100

print("Time Spent Above 80% Occupancy:")
print(time_critical_pct.sort_values(ascending=False))

# Output example:
# SAM Name
# R2      45.3%
# C2      42.1%
# R3      38.7%
# ...
```

### Example 3: Table Utilization Analysis

```python
import pandas as pd

# Load table data
df_tables = pd.read_csv('data/output/mesas.csv')

# Calculate utilization for each table
for table_name in df_tables['nome'].unique():
    table_data = df_tables[df_tables['nome'] == table_name]
    
    # Time with material (active)
    active_time = (table_data['quantidade_atual'] > 0).sum()
    total_time = len(table_data)
    utilization = (active_time / total_time) * 100
    
    print(f"{table_name}: {utilization:.1f}% utilization")

# Output example:
# MG1: 87.3% utilization
# MG2: 91.2% utilization
# MG3: 89.5% utilization
# ...
```

### Example 4: Reallocation Event Analysis

```python
import pandas as pd
import matplotlib.pyplot as plt

# Load reallocation events
df_swaps = pd.read_csv('data/output/trocas_mesas.csv')

print(f"Total reallocations: {len(df_swaps)}")

# Count reallocations by table
swaps_by_table = df_swaps['mesa'].value_counts()
print("\nReallocations by table:")
print(swaps_by_table)

# Plot reallocation timeline
plt.figure(figsize=(12, 6))
plt.scatter(df_swaps['t'], df_swaps['mesa'], alpha=0.6)
plt.xlabel('Time (minutes)')
plt.ylabel('Table')
plt.title('Table Reallocation Events Over Time')
plt.grid(True, alpha=0.3)
plt.savefig('reallocation_events.png', dpi=300)
plt.show()
```

### Example 5: Throughput Calculation

```python
import pandas as pd

# Load SSP data
df_ssps = pd.read_csv('data/output/ssps.csv')

# Get final state (last time step)
final_state = df_ssps[df_ssps['t'] == df_ssps['t'].max()]

# Calculate total material in SSPs
total_output = final_state['quantidade_atual'].sum()
simulation_time_hours = df_ssps['t'].max() / 60

throughput = total_output / simulation_time_hours

print(f"Total output: {total_output:,.0f} kg")
print(f"Simulation time: {simulation_time_hours:.1f} hours")
print(f"Throughput: {throughput:,.0f} kg/hour")

# Output example:
# Total output: 3,245,678 kg
# Simulation time: 133.3 hours
# Throughput: 24,342 kg/hour
```

## Common Scenarios

### Scenario 1: Testing New Equipment Layout

**Goal**: Evaluate if adding a 9th gravity table improves throughput

**Steps**:
1. Add new table to configuration:

```python
# config/settings.py
LISTA_MESA_GRAVIDADE = {
    # ... existing tables ...
    "MG9": {"nome": "MG9", "numero": 9, "silos_permitidos": ["SSP01", "SSP02", ...]},
}
```

2. Update SAM connections:

```python
# Allow more SAMs to use the new table
LISTA_SILOS_ANTES_MESA = {
    "R2": {"nome": "R2", "numero": 13, "mesas_permitidas": ["MG2", "MG3", "MG8", "MG9"]},
    # ... update others as needed ...
}
```

3. Run simulation and compare throughput with baseline

### Scenario 2: Optimizing for Specific Hybrid

**Goal**: Test performance when processing mostly one hybrid type

**Steps**:
1. Modify initialization to use specific hybrid:

```python
# src/simulation_initializer.py

# Instead of random.choice(HIBRIDOS), use:
selected_hybrid = "H1"  # Force specific hybrid

# Or create distribution:
import numpy as np
selected_hybrid = np.random.choice(
    HIBRIDOS, 
    p=[0.40, 0.30, 0.15, 0.10, 0.03, 0.01, 0.005, 0.005]  # H1 is 40%
)
```

2. Run simulation and analyze cleaning cycle frequency

### Scenario 3: Capacity Planning

**Goal**: Determine minimum equipment needed for target throughput

**Steps**:
1. Set target throughput:

```python
target_throughput = 30000  # kg/hour
```

2. Run simulations with different equipment counts
3. Plot throughput vs. equipment count
4. Find minimum configuration meeting target

## Troubleshooting

### Issue: Simulation Stops Immediately

**Symptoms**:
```
============================================================
SEED CLASSIFICATION TOWER SIMULATOR
============================================================
Initializing simulation environment...
  - 48 threshing silos
  - 2 buffer silos
  - 14 SAMs
  - 8 gravity tables
  - 32 SSPs

Starting simulation...
```
(Then nothing)

**Solution**: Check that threshing silos have initial inventory. Verify in `simulation_initializer.py` that silos are being filled.

### Issue: No Output Files Generated

**Symptoms**: Simulation completes but CSV files not created

**Solution**:
```python
# Check output directory exists
import os
os.makedirs('data/output', exist_ok=True)

# Check write permissions
# Try running with administrator/sudo if needed
```

### Issue: Very Slow Simulation

**Symptoms**: Simulation takes minutes instead of seconds

**Solution**:
```python
# Reduce logging frequency (edit main.py)
if t % 10 == 0:  # Log every 10 minutes instead of every minute
    for sam in silos_antes_mesa.values():
        sam.registrar_log(dados_silos_antes_mesa, t)
```

### Issue: Memory Error

**Symptoms**: `MemoryError` during long simulations

**Solution**:
```python
# Reduce simulation time
MINUTOS_SIMULACAO = 4000  # Instead of 8000

# Or flush logs periodically to disk
if t % 1000 == 0:
    # Save intermediate results
    df_temp = pd.DataFrame(dados_silos_antes_mesa)
    df_temp.to_csv(f'data/output/sam_checkpoint_{t}.csv', index=False)
    dados_silos_antes_mesa.clear()  # Free memory
```

## Advanced Usage

### Custom Allocation Algorithm

Create your own allocation strategy:

```python
# src/models/process_controller.py

def custom_allocation(self, tables: dict, sams: dict):
    """
    Your custom allocation logic.
    
    Example: Always prioritize SAMs with names starting with 'R'
    """
    allocation = {}
    
    # Separate R-type and C-type SAMs
    r_sams = {k: v for k, v in sams.items() if k.startswith('R')}
    c_sams = {k: v for k, v in sams.items() if k.startswith('C')}
    
    # Allocate to R-type first
    for sam_name, sam in r_sams.items():
        for table_name in sam.mesas_permitidas:
            if table_name in tables and tables[table_name].SAM_origem_atual is None:
                allocation[sam_name] = table_name
                tables[table_name].SAM_origem_atual = sam_name
                break
    
    # Then C-type
    for sam_name, sam in c_sams.items():
        # Similar logic...
        pass
    
    return allocation
```

Then use it in `main.py`:
```python
# Replace the allocation call
available_tables, ordered_sams, selected_tables, sam_scores = \
    processo.custom_allocation(mesas, silos_antes_mesa)
```

---

For more examples and community contributions, visit the GitHub discussions page.
