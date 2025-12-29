# Algorithm Documentation

## Overview

This document provides detailed explanations of the core allocation algorithms used in the Seed Classification Tower Simulator.

## 1. SAM-to-Table Allocation

### Problem Statement

Given:
- 14 SAMs (Pre-Mesa Silos) with varying occupancy levels
- 8 Gravity Tables with limited availability
- Physical constraints (each SAM can only connect to specific tables)
- Critical constraint: If any SAM reaches 100%, entire process stops

Find: Optimal table assignments to maximize throughput while preventing overflow

### Algorithm A: Priority-Based Allocation

**Function**: `definir_mesa_para_cada_SAM_bruno()`

**Two-Phase Strategy**:

#### Phase 1: Exclusive Table Assignment

```
Input: SAMs sorted by distribution percentage (descending)
Output: Initial assignments for SAMs with exclusive access

For each SAM in sorted order:
    compatible_tables = tables this SAM can use
    
    For each table in compatible_tables:
        other_sams = SAMs that can also use this table
        
        If other_sams is empty:  # Exclusive table
            Assign table to SAM
            Mark table as occupied
            Break
```

**Rationale**: SAMs with exclusive access to tables should be assigned immediately to avoid blocking.

#### Phase 2: Competitive Assignment

```
Input: Unassigned SAMs, available tables
Output: Remaining assignments based on priority

For each unassigned SAM:
    priority_score = distribution_pct + (occupancy * 100)
    
    For each compatible table:
        If table is idle:
            Assign to highest priority SAM
            Update table status
            Break
```

**Priority Formula**:
```
score = distribution_percentage + (current_occupancy * 100)
```

**Example**:
- SAM R2: distribution = 6.25%, occupancy = 70% → score = 76.25
- SAM C3: distribution = 6.25%, occupancy = 40% → score = 46.25
- R2 gets priority

#### Critical Reallocation

When SAM occupancy ≥ 90% without assigned table:

```
For each compatible table:
    current_owner = table.assigned_SAM
    
    If current_owner exists:
        occupancy_difference = SAM.occupancy - current_owner.occupancy
        
        If occupancy_difference > 0.30:  # 30% threshold
            Deallocate table from current_owner
            Trigger cleaning cycle
            Assign table to critical SAM
            Log reallocation event
            Break
```

**Time Complexity**: O(n × m) where n = SAMs, m = tables

---

### Algorithm B: Occupancy-Weighted Allocation

**Function**: `definir_mesa_para_cada_SAM()`

**Strategy**: Heavily prioritize fill levels over distribution ratios

```
For each SAM:
    score = 0.9 × occupancy + 0.1 × distribution_pct
    
Sort SAMs by score (descending)

For each SAM in sorted order:
    If SAM already has compatible active table:
        Continue using that table
    Else:
        Find best available compatible table
        Assign to SAM
```

**Table Selection Scoring**:

```
If table is empty:
    table_score = 3.0
Else if table is already assigned to this SAM:
    table_score = 4.0 × (free_capacity / total_capacity)
Else if table is compatible but assigned to other SAM:
    table_score = 2.0 × (free_capacity / total_capacity)
```

**Comparison**:

| Aspect | Priority-Based | Occupancy-Weighted |
|--------|---------------|-------------------|
| Focus | Distribution balance | Overflow prevention |
| Reallocation frequency | Lower | Higher |
| Occupancy variance | Higher | Lower |
| Best for | Stable operations | Variable flow rates |

---

## 2. Table-to-SSP Allocation

### Problem Statement

Given:
- 8 Gravity Tables processing different hybrid/class combinations
- 32 SSPs (Final Storage Silos)
- Constraint: SSPs cannot mix different hybrids or classes
- Physical constraint: Each table can only send to specific SSPs

Find: Compatible SSP for each table's current material

### Algorithm

**Function**: `definir_SSP_para_cada_MG()`

```
For each active table:
    current_hybrid = table.hybrid
    current_class = table.class
    
    # Try to maintain current SSP
    If table.current_SSP exists:
        If SSP.is_compatible(hybrid, class):
            If SSP.has_capacity():
                Continue using SSP
                Next table
    
    # Find new compatible SSP
    For each allowed_SSP in table.compatible_SSPs:
        If SSP.is_empty() OR SSP.matches(hybrid, class):
            If SSP.has_capacity():
                Assign SSP to table
                Break
    
    # No compatible SSP found
    If no assignment made:
        table.status = WAITING
        table.SSP = None
```

**Compatibility Check**:

```python
def is_compatible(SSP, hybrid, seed_class):
    # Empty SSP accepts any valid material
    if SSP.stored_hybrid is None:
        return True
    
    # Must match stored hybrid
    if SSP.stored_hybrid != hybrid:
        return False
    
    # Must match stored class
    if len(SSP.stored_classes) > 0:
        if seed_class not in SSP.stored_classes:
            return False
    
    return True
```

**Time Complexity**: O(t × s) where t = tables, s = SSPs per table

---

## 3. Silo Selection Algorithms

### Threshing Silo Selection

**Function**: `definir_silo()`

```
If no current silo OR current silo is empty:
    start_index = next_index
    
    For i in range(total_silos):
        index = (start_index + i) % total_silos  # Circular search
        
        If silo[index].quantity > 0:
            Select silo[index]
            Return
    
    No silo available
Else:
    Continue with current silo
```

**Circular Search**: Ensures fair distribution across all silos

### Buffer Silo Selection

**Function**: `definir_silo_pulmao_encher()`

Similar to threshing silo but checks for available capacity instead of quantity:

```
If no current buffer OR current buffer is full:
    Find next buffer with available capacity
Else:
    Continue filling current buffer
```

---

## 4. Constraint Enforcement

### No-Mix Constraint

Implemented at multiple levels:

1. **SSP Level**: Checks before accepting any batch
2. **Table Level**: Validates SAM compatibility
3. **Transfer Level**: Verifies before material movement

### Critical Overflow Prevention

```
At each simulation step:
    For each SAM:
        If occupancy >= 0.95:
            trigger_high_priority_mode()
        
        If occupancy >= 1.00:
            halt_entire_process()
            raise_critical_alert()
```

### Cleaning Cycle Enforcement

```
When hybrid change detected:
    cleaning_mode = True
    pending_silo = next_silo
    
    While cleaning_mode:
        # Continue emptying SAMs and tables
        # No new material accepted
        
        If all(SAM.quantity == 0) AND all(Table.quantity == 0):
            Wait 3 minutes  # Physical cleaning time
            cleaning_mode = False
            Activate pending_silo
```

---

## Performance Optimization

### Time Complexity Summary

| Operation | Complexity | Frequency |
|-----------|-----------|-----------|
| SAM-to-Table allocation | O(n × m) | Every time step |
| Table-to-SSP allocation | O(t × s) | Every time step |
| Silo selection | O(n) | Every time step |
| Material transfer | O(1) | Per equipment pair |

### Space Complexity

- Equipment state: O(total_equipment)
- Inventory tracking: O(equipment × hybrid_types × classes)
- Log storage: O(time_steps × equipment)

### Optimization Techniques

1. **Early Termination**: Stop searching once compatible assignment found
2. **Caching**: Maintain current assignments, only reallocate when necessary
3. **Priority Sorting**: Pre-sort to minimize comparison operations
4. **Circular Indexing**: O(1) next silo selection

---

## Testing and Validation

### Edge Cases Handled

1. All SAMs full simultaneously
2. No compatible SSP available
3. Hybrid change mid-process
4. Equipment at exactly 100% capacity
5. Multiple SAMs requesting same table

### Validation Metrics

- No SAM overflow during simulation
- All material accounted for (conservation of mass)
- No hybrid mixing in SSPs
- Cleaning cycles enforced on hybrid changes
- Fair distribution across equipment

---

## Future Enhancements

Potential algorithm improvements:

1. **Predictive Allocation**: Use trend analysis to anticipate SAM filling
2. **Multi-Objective Optimization**: Balance throughput, occupancy variance, and cleaning cycles
3. **Machine Learning**: Learn optimal allocation patterns from historical data
4. **Real-Time Adjustment**: Dynamic flow rate modification based on bottlenecks
