# Seed Classification Process Description

## Introduction

This document provides a comprehensive overview of the seed classification process simulated by this software.

## Process Overview

The seed classification tower is a multi-stage industrial system designed to separate seeds by size, shape, and quality. The process flow consists of five main stages:

1. **Threshing Silos** - Initial storage of unprocessed seeds
2. **Buffer Silos** - Intermediate buffering and flow regulation
3. **SAMs (Pre-Mesa Silos)** - Classification staging area
4. **Gravity Tables** - Physical separation equipment
5. **SSPs (Final Storage)** - Classified product storage

## Stage 1: Threshing Silos

### Purpose
Store large quantities of freshly threshed seeds before processing.

### Characteristics
- **Count**: 48 silos (24 per production line)
- **Capacity**: 150,000 kg (150 tons) per silo
- **Material**: Unclassified seeds of a single hybrid type
- **Flow Rate**: 100 kg/min to buffer silos

### Key Rules
- Each silo contains only ONE hybrid type
- Seeds exit via gravity flow
- Selection is sequential (silo 1, then 2, then 3...)
- When hybrid changes, cleaning cycle is triggered

## Stage 2: Buffer Silos

### Purpose
Provide intermediate storage and flow regulation between threshing and classification.

### Characteristics
- **Count**: 2 silos
- **Capacity**: 20,000 kg (20 tons) per silo
- **Flow Rate In**: 100 kg/min from threshing
- **Flow Rate Out**: 90 kg/min to SAMs (distributed)

### Distribution Logic
Material from buffer silos is distributed to SAMs according to predetermined percentages based on sieve analysis:

| Seed Class | Distribution % | Target SAM |
|------------|---------------|------------|
| R1 | 6.25% | SAM-R1 |
| R2 | 6.25% | SAM-R2 |
| R3 | 6.25% | SAM-R3 |
| R4 | 6.25% | SAM-R4 |
| C1 | 6.25% | SAM-C1 |
| C2 | 6.25% | SAM-C2 |
| C3 | 6.25% | SAM-C3 |
| C4 | 6.25% | SAM-C4 |
| R2C | 6.25% | SAM-R2C |
| R3C | 6.25% | SAM-R3C |
| R4C | 6.25% | SAM-R4C |
| C2C | 6.25% | SAM-C2C |
| C3C | 6.25% | SAM-C3C |
| C4C | 6.25% | SAM-C4C |

**Note**: Actual distribution may vary based on hybrid characteristics.

## Stage 3: SAMs (Silos Antes Mesa / Pre-Mesa Silos)

### Purpose
Buffer specific seed classes before gravity table processing.

### Characteristics
- **Count**: 14 silos (one per seed class)
- **Capacity**: 5,000 kg per silo (with 2 exceptions at 1,000 kg)
- **Flow Rate Out**: 80 kg/min to tables

### Critical Importance
**SAMs are the bottleneck of the entire system**:
- If ANY SAM reaches 100% capacity, the ENTIRE process must stop
- Buffer silos cannot empty
- Threshing silos cannot discharge
- Production halts

### Table Connectivity
Each SAM can only send to specific gravity tables based on physical piping:

| SAM | Compatible Tables |
|-----|------------------|
| R1 | MG1, MG4 |
| R2 | MG2, MG3, MG8 |
| R3 | MG5, MG6, MG7 |
| R4 | MG1, MG4 |
| C1 | MG1, MG4 |
| C2 | MG2, MG3, MG8 |
| C3 | MG5, MG6 |
| C4 | MG1, MG4 |
| R2C | MG2, MG3, MG8 |
| R3C | MG5, MG6 |
| R4C | MG1, MG4 |
| C2C | MG2, MG3 |
| C3C | MG5, MG6 |
| C4C | MG1, MG4 |

## Stage 4: Gravity Tables

### Purpose
Perform physical separation of seeds using gravity and vibration.

### Characteristics
- **Count**: 8 tables (MG1 through MG8)
- **Capacity**: 5,000 kg holding capacity
- **Processing Rate**: 45 kg/min
- **Cleaning Time**: 3 minutes when switching hybrids

### How Gravity Tables Work
Gravity tables separate seeds using:
1. **Vibration**: Creates stratification by density
2. **Airflow**: Lifts lighter material
3. **Tilted Surface**: Heavier seeds climb upward
4. **Multiple Outlets**: Different grades exit at different points

### Operational Constraints
- Can only process from ONE SAM at a time
- Cannot mix different hybrids
- Requires cleaning between hybrid changes
- Must have available SSP to discharge material

### Table-to-SSP Connectivity

Each table can send to specific SSPs:

**MG1** → SSP09, SSP10, SSP11, SSP12, SSP13, SSP14, SSP15, SSP16

**MG2** → SSP01, SSP02, SSP03, SSP04, SSP05, SSP06, SSP07, SSP08

**MG3** → SSP01, SSP02, SSP03, SSP04, SSP05, SSP06, SSP07, SSP08

**MG4** → SSP01, SSP02, SSP03, SSP04, SSP05, SSP06, SSP07, SSP08

**MG5** → SSP17, SSP18, SSP19, SSP20, SSP21, SSP22, SSP23, SSP24

**MG6** → SSP10, SSP12, SSP14, SSP16, SSP17, SSP19, SSP21, SSP23

**MG7** → SSP25, SSP27, SSP29, SSP31

**MG8** → SSP26, SSP28, SSP30, SSP32

## Stage 5: SSPs (Final Storage Silos)

### Purpose
Store classified, ready-for-packaging seeds.

### Characteristics
- **Count**: 32 silos
- **Capacity**: 20,000 kg (20 tons) per silo
- **Material**: Classified seeds

### Critical Constraint: No Mixing
Each SSP can only contain:
- ONE hybrid type
- ONE seed class

Once an SSP starts receiving a specific hybrid/class combination, it CANNOT accept any other combination until completely emptied.

### Example
- SSP01 receives Hybrid H3, Class R1
- SSP01 is now dedicated to H3-R1
- Cannot receive H3-R2 (different class)
- Cannot receive H4-R1 (different hybrid)
- Must be emptied and cleaned to change

## Process Control Logic

### Normal Operation Flow

```
1. Threshing Silo extracts → Buffer Silo
   - Rate: 100 kg/min
   - Continues until buffer is full

2. Buffer Silo distributes → SAMs
   - Rate: 90 kg/min total (divided by distribution %)
   - Each SAM receives its percentage

3. SAMs send → Gravity Tables
   - Rate: 80 kg/min per active SAM-Table pair
   - Table assignment based on allocation algorithm

4. Tables process → SSPs
   - Rate: 45 kg/min per table
   - SSP selection based on compatibility

5. SSPs accumulate material
   - No output in simulation (represents packaging stage)
```

### Hybrid Change Sequence

When threshing silo changes hybrids:

```
1. DETECT: New silo has different hybrid
2. CLEANING MODE ACTIVATED
   - Stop new material from threshing silos
   - Continue processing existing material in SAMs/Tables
3. DRAIN PHASE
   - SAMs empty to tables
   - Tables empty to SSPs
4. WAIT: All SAMs = 0 kg AND All Tables = 0 kg
5. CLEAN: 3-minute cleaning cycle
6. RESUME: Activate new threshing silo with new hybrid
```

### Allocation Decision Making

**Every Simulation Time Step**:

1. **Evaluate SAM Occupancy**
   - Identify SAMs above 90% (critical)
   - Calculate priority scores

2. **Allocate Tables to SAMs**
   - Assign exclusive tables first
   - Assign shared tables by priority
   - Reallocate from low-priority if needed

3. **Allocate SSPs to Tables**
   - Maintain current SSP if possible
   - Find compatible alternative if needed
   - Wait if no compatible SSP available

4. **Execute Material Transfers**
   - Threshing → Buffer
   - Buffer → SAMs (distributed)
   - SAMs → Tables (if assigned)
   - Tables → SSPs (if assigned)

5. **Log All States**
   - Record quantities, occupancies, assignments
   - Track reallocation events

## Performance Metrics

### Throughput
Total material processed per unit time:
```
Throughput = Sum(SSP quantities) / Simulation time
```

### Bottleneck Analysis
Identify limiting equipment:
- SAM occupancy trends
- Table utilization rates
- SSP availability

### Efficiency Indicators
- Average SAM occupancy
- Table idle time percentage
- Cleaning cycle frequency
- Reallocation event count

## Common Issues and Solutions

### Issue 1: SAM Overflow
**Symptoms**: SAM approaching 100% without table assignment

**Solutions**:
- Increase priority weight for high-occupancy SAMs
- Add more compatible tables
- Increase table processing rate
- Reduce buffer-to-SAM flow rate

### Issue 2: SSP Shortage
**Symptoms**: Tables waiting, SSPs all full or incompatible

**Solutions**:
- Add more SSPs
- Increase SSP capacity
- Reduce cleaning time for faster turnover
- Better hybrid sequencing in threshing silos

### Issue 3: Frequent Hybrid Changes
**Symptoms**: Excessive cleaning cycles, low throughput

**Solutions**:
- Group same hybrids together in threshing silos
- Increase threshing silo capacity to reduce changes
- Reduce cleaning cycle time (if physically possible)

## Simulation Parameters

Default values (can be modified in `config/settings.py`):

| Parameter | Value | Unit |
|-----------|-------|------|
| Simulation time | 8000 | minutes |
| Time step | 1 | minute |
| Threshing capacity | 150000 | kg |
| Buffer capacity | 20000 | kg |
| SAM capacity | 5000 | kg |
| Table capacity | 5000 | kg |
| SSP capacity | 20000 | kg |
| Threshing flow | 100 | kg/min |
| Buffer flow | 90 | kg/min |
| SAM flow | 80 | kg/min |
| Table flow | 45 | kg/min |
| Cleaning time | 3 | minutes |

## Conclusion

The seed classification process is a complex, tightly-coupled system where every stage affects the others. The simulation models these interdependencies to help optimize equipment allocation, prevent bottlenecks, and maximize throughput while respecting physical and operational constraints.
