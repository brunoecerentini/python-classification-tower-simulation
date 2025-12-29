# 🌱 Seed Classification Tower Simulator

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Status](https://img.shields.io/badge/Status-Active-success.svg)
![Code Style](https://img.shields.io/badge/code%20style-PEP8-orange.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)

> **A sophisticated discrete-event simulation system for industrial seed processing optimization**

## 📋 Overview

An advanced **discrete-event simulation** engine designed to model and optimize industrial seed classification processes. This project simulates the complete material flow from threshing silos through multi-stage classification, gravity separation, and final storage systems.

### 🎯 Key Capabilities

The simulator addresses critical operational challenges in seed processing facilities:

- **🔄 Dynamic Resource Allocation**: Intelligently assigns gravity tables to SAMs based on priority algorithms
- **⚠️ Bottleneck Prevention**: Monitors and prevents SAM overflow that would halt the entire process
- **📊 Process Optimization**: Identifies optimal equipment allocation strategies to maximize throughput
- **🔍 What-If Analysis**: Tests different operational scenarios without disrupting production
- **📈 Performance Analytics**: Generates comprehensive CSV datasets for deep analysis

### 💡 Real-World Applications

- **Capacity Planning**: Determine optimal equipment counts before facility expansion
- **Operational Strategy**: Compare allocation algorithms (priority-based vs. occupancy-weighted)
- **Training Tool**: Educate operators on process interdependencies
- **Maintenance Scheduling**: Identify low-impact windows for equipment downtime

## 🏭 Process Flow

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Threshing  │───▶│   Buffer    │───▶│   SAMs      │───▶│  Gravity    │───▶│    SSPs     │
│   Silos     │    │   Silos     │    │ (Pre-Mesa)  │    │   Tables    │    │   (Final)   │
│   (48x)     │    │   (2x)      │    │   (14x)     │    │   (8x)      │    │   (32x)     │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
     150t              20t               5t              5t                   20t
   per silo         per silo          per silo        per table            per silo
```

### Key Constraints
- **No hybrid mixing**: Each silo can only contain one seed hybrid type
- **SAM criticality**: If any SAM reaches 100% capacity, the entire process stops
- **Table exclusivity**: Each gravity table can only process seeds from one SAM at a time
- **SSP compatibility**: Each table can only send to specific SSPs based on layout

## 🚀 Key Features

### Simulation Engine
- ⏱️ **Discrete-Time Stepping**: Configurable time resolution (default: 1 minute intervals)
- 🔄 **Event-Driven Processing**: Efficient state transitions and material flow modeling
- 🎲 **Stochastic Initialization**: Random hybrid distribution for realistic scenario testing
- ⚡ **High Performance**: Simulates 8000+ minutes of operation in seconds

### Intelligent Algorithms
- 🧠 **Priority-Based Allocation**: Distributes gravity tables based on SAM occupancy and class distribution
- 🔀 **Dynamic Reallocation**: Automatically reassigns tables when SAMs approach capacity
- 🧹 **Hybrid Change Management**: Enforces cleaning cycles when switching seed types
- 📐 **Constraint Satisfaction**: Ensures physical and logical compatibility rules

### Monitoring & Analysis
- 📊 **Comprehensive Logging**: Tracks every equipment state at each time step
- 📁 **CSV Export**: Generates analysis-ready datasets for each equipment type
- 🔍 **Event Tracking**: Records all table reallocation events with occupancy metrics
- 📈 **Performance Metrics**: Calculates throughput, occupancy rates, and bottleneck indicators

### Industrial Integration (Optional)
- 🏭 **OPC-UA Support**: Real-time connectivity to SCADA/PLC systems
- 📡 **Bidirectional Communication**: Read live data and write simulation results
- 🔄 **Snapshot Writer**: Periodic state publishing for visualization dashboards

## 📁 Project Structure

```
seed-classification-simulator/
├── README.md                    # This file
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
├── .gitignore                   # Git ignore rules
│
├── config/
│   └── settings.py              # All simulation parameters and equipment configs
│
├── src/
│   ├── main.py                  # Main simulation loop
│   ├── models/
│   │   ├── equipment_base.py    # Base classes for all equipment
│   │   ├── process_controller.py # Process logic and allocation algorithms
│   │   └── equipment_classes.py # Silo, Table, and SSP classes
│   └── utils/
│       └── helpers.py           # Utility functions
│
├── opc_integration/             # OPC-UA integration (optional)
│   ├── logger.py                # Data logger from OPC server
│   └── writer.py                # Snapshot writer to OPC server
│
├── data/
│   └── output/                  # Simulation output CSVs
│
└── docs/
    └── process_description.md   # Detailed process documentation
```

## ⚙️ Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/seed-classification-simulator.git
cd seed-classification-simulator
```

2. **Create virtual environment (recommended)**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment (for OPC integration only)**
```bash
cp .env.example .env
# Edit .env with your OPC server settings
```

## 🎮 Usage

### Running the Simulation

```bash
python src/main.py
```

The simulation will:
1. Initialize all equipment (silos, tables, SSPs)
2. Run for the configured simulation time
3. Generate CSV files with state logs for each equipment type

### Output Files

| File | Description |
|------|-------------|
| `dados_silo_debulha.csv` | Threshing silo states over time |
| `dados_silo_pulmao.csv` | Buffer silo states |
| `dados_silos_antes_mesa.csv` | SAM (Pre-Mesa) silo states |
| `mesas.csv` | Gravity table states |
| `ssps.csv` | Final storage silo states |
| `trocas_mesas.csv` | Table reallocation events |

### Configuration

Edit `config/settings.py` to customize:

```python
# Equipment capacities (kg)
CAPACIDADE_SILO_DEBULHA = 150000    # Threshing silo capacity
CAPACIDADE_SILO_PULMAO = 20000      # Buffer silo capacity
CAPACIDADE_SAM = 5000               # Pre-mesa silo capacity
CAPACIDADE_MESA_GRAVIDADE = 5000    # Gravity table capacity
CAPACIDADE_SSP = 20000              # Final silo capacity

# Flow rates (kg/min)
TAXA_ESCOAMENTO_DEBULHA = 100       # Threshing to buffer
TAXA_ESCOAMENTO_SILO_PULMAO = 90    # Buffer to SAMs
TAXA_ESCOAMENTO_SAM = 80            # SAM to tables
TAXA_ESCOAMENTO_MESA_GRAVIDADE = 45 # Table to SSP

# Simulation parameters
MINUTOS_SIMULACAO = 8000            # Total simulation time
```

## 📊 Data Analysis

The output CSVs can be analyzed using:
- **Power BI** (included `.pbix` template)
- **Python pandas/matplotlib**
- Any data visualization tool

Example analysis in Python:
```python
import pandas as pd
import matplotlib.pyplot as plt

# Load SAM data
df = pd.read_csv('data/output/dados_silos_antes_mesa.csv')

# Plot occupancy over time
df.groupby('t')['percentual_ocupacao'].mean().plot()
plt.title('Average SAM Occupancy Over Time')
plt.xlabel('Time (minutes)')
plt.ylabel('Occupancy %')
plt.show()
```

## 🔌 OPC-UA Integration (Optional)

For real-time integration with industrial systems:

1. Configure OPC server in `.env`:
```env
OPC_SERVER_URL=opc.tcp://your-server:49320
```

2. Run the logger:
```bash
python opc_integration/logger.py
```

3. Run the snapshot writer:
```bash
python opc_integration/writer.py
```

## 🧪 Technical Deep Dive

### Core Algorithms

#### 1. Priority-Based SAM-to-Table Allocation

**Algorithm**: `definir_mesa_para_cada_SAM_bruno()`

This two-phase allocation strategy prevents SAM overflow while respecting physical constraints:

**Phase 1 - Exclusive Assignment**
```
For each SAM (sorted by distribution percentage):
    Identify tables that ONLY this SAM can use
    If exclusive table exists and is available:
        Assign immediately
```

**Phase 2 - Competitive Assignment**
```
For remaining unassigned SAMs:
    Calculate priority score = distribution% + (occupancy% * 100)
    For each compatible table:
        If table is idle:
            Assign to highest priority SAM
```

**Critical Reallocation** (occupancy ≥ 90%):
```
If SAM reaches critical level and has no table:
    Find table assigned to lower-occupancy SAM
    If (current_SAM_occupancy - other_SAM_occupancy) > 30%:
        Steal table from lower-priority SAM
        Trigger cleaning cycle
        Reassign to critical SAM
```

#### 2. Occupancy-Weighted Allocation (Alternative)

**Algorithm**: `definir_mesa_para_cada_SAM()`

An alternative strategy that heavily weights current fill levels:

```
score = 0.9 * fill_level + 0.1 * distribution_percentage
```

This approach prioritizes preventing overflow over maintaining distribution ratios.

#### 3. Table-to-SSP Allocation

**Algorithm**: `definir_SSP_para_cada_MG()`

**Strategy**:
1. **Maintain Continuity**: Keep current SSP if compatible and has capacity
2. **Find Compatible**: Search allowed SSPs for matching hybrid/class
3. **Enforce Purity**: Reject if SSP contains different hybrid/class

```python
# Compatibility check
if SSP.hybrid == None or SSP.hybrid == table.hybrid:
    if SSP.class == None or SSP.class == table.class:
        COMPATIBLE = True
```

### Constraint Management

#### No-Mix Rules
- **SSPs**: Cannot mix different hybrids or classes
- **Tables**: Cannot process from multiple SAMs simultaneously
- **SAMs**: Must send to compatible tables based on physical piping layout

#### Critical Thresholds
- **SAM Overflow**: ≥95% triggers high-priority mode; 100% stops entire process
- **Buffer Full**: Stops upstream threshing silo extraction
- **SSP Full**: Forces table to find alternative storage

#### Cleaning Cycles
When hybrid changes:
1. **Drain Phase**: Current SAM and table must reach 0 kg
2. **Clean Phase**: 3-minute countdown (simulates physical cleaning)
3. **Resume Phase**: New hybrid processing begins

```python
if all(sam.qty == 0 for sam in SAMs) and all(table.qty == 0 for table in Tables):
    cleaning_complete = True
    advance_to_next_silo()
```

### Performance Characteristics

| Metric | Value |
|--------|-------|
| Simulation Speed | ~8000 min in <30 seconds |
| Equipment Count | 48 silos + 14 SAMs + 8 tables + 32 SSPs |
| State Logs | ~800k records per 8000-minute run |
| Memory Usage | <500 MB for full simulation |

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🎓 Skills Demonstrated

This project showcases expertise in:

- **🐍 Python Development**: Object-oriented design, data structures, algorithms
- **🏭 Industrial Engineering**: Process modeling, constraint satisfaction, optimization
- **📊 Data Analysis**: Pandas, CSV processing, time-series data handling
- **🔬 Simulation**: Discrete-event systems, state machines, event-driven architecture
- **🏗️ Software Architecture**: Modular design, separation of concerns, configuration management
- **📡 Industrial Protocols**: OPC-UA integration, SCADA connectivity
- **📝 Documentation**: Comprehensive code comments, README, technical writing
- **🧪 Testing**: Scenario validation, edge case handling, constraint verification

## 📚 Learning Resources

If you're interested in discrete-event simulation or industrial process modeling:

- **SimPy**: Python framework for process-based discrete-event simulation
- **Plant Simulation**: Professional tool for manufacturing process modeling
- **OPC Foundation**: Standards for industrial communication protocols
- **Theory of Constraints**: Goldratt's methodology for bottleneck management

## 🤝 Contributing

Contributions are welcome! Whether you want to:
- 🐛 Report a bug
- 💡 Suggest a new feature
- 📝 Improve documentation
- 🔧 Submit a pull request

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👤 Author

**Bruno** - Simulation & Process Optimization Engineer

[![GitHub](https://img.shields.io/badge/GitHub-Follow-black?style=social&logo=github)](https://github.com/yourusername)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-blue?style=social&logo=linkedin)](https://linkedin.com/in/yourprofile)

---

## ⭐ Acknowledgments

*This project was developed as part of an industrial process optimization initiative for seed classification operations. The simulation engine has been used to support capacity planning and operational decision-making in production environments.*

---

<div align="center">

**If you found this project useful, please consider giving it a ⭐!**

*Built with 💚 for the agricultural technology industry*

</div>

