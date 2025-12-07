# Job Shop Scheduling Project

A flexible framework for solving Job Shop Scheduling Problems (JSP) using multiple algorithms.

## Project Structure

```
jobshop_scheduling/
├── data/                      # Job shop instance files
│   ├── jobshop1.txt          # OR-Library instances (abz, ft, la, orb, etc.)
│   └── jobshop2.txt          # Additional instances
├── src/                       # Source code
│   ├── __init__.py           # Package initialization
│   ├── data_loader.py        # Instance file parser
│   ├── utils.py              # Utility functions
│   └── solvers/              # Solver implementations
│       ├── __init__.py
│       ├── base_solver.py    # Abstract base class
│       ├── greedy_solver.py  # [TODO]
│       ├── csp_solver.py     # [TODO]
│       ├── dp_solver.py      # [TODO]
│       └── ga_solver.py      # [TODO]
├── scripts/                   # Execution scripts
│   ├── run_single.py         # [TODO]
│   ├── run_comparison.py     # [TODO]
│   └── run_batch.py          # [TODO]
├── results/                   # Output directory
├── requirements.txt          # Dependencies
└── README.md                 # This file
```

## Installation

```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Quick Start

### 1. Test Data Loading

```bash
python src/data_loader.py
```

Expected output:
```
Testing data loader...
Loaded X instances from jobshop1.txt
Total instances loaded: X
Available instances: ['abz5', 'abz6', 'abz7', ...]
```

### 2. Test Utilities

```bash
python src/utils.py
```

This will show lower bounds and horizons for the first instance.

### 3. Use in Python

```python
from src.data_loader import get_instance, load_all_instances
from src.utils import compute_lower_bound, compute_horizon

# Load a specific instance
instance = get_instance('abz5', './data')
print(f"Instance: {instance}")
print(f"Lower bound: {compute_lower_bound(instance)}")

# Load all instances
instances = load_all_instances('./data')
print(f"Total: {len(instances)} instances")
```

## Data Format

The project uses the OR-Library format for job shop instances:

```
instance <name>
<description>
<num_jobs> <num_machines>
<machine_0> <time_0> <machine_1> <time_1> ... (job 1)
<machine_0> <time_0> <machine_1> <time_1> ... (job 2)
...
```

Example (abz5):
```
instance abz5
Adams, Balas, and Zawack 10x10 instance
10 10
4 88 8 68 6 94 5 99 1 67 2 89 9 77 7 99 0 86 3 92
5 72 3 50 6 69 4 75 2 94 8 66 0 92 1 82 7 94 9 63
...
```

## Components

### Data Loader (`data_loader.py`)
- `JobShopData`: Container class for instances
- `parse_jobshop_file()`: Parse OR-Library format files
- `load_all_instances()`: Load all instances from directory
- `get_instance()`: Get specific instance by name

### Utilities (`utils.py`)
- `compute_horizon()`: Upper bound on makespan
- `compute_lower_bound()`: Tight lower bound (max of critical path and machine load)
- `validate_schedule()`: Check if schedule satisfies all constraints
- `compute_makespan()`: Get completion time
- `compute_statistics()`: Detailed schedule metrics

### Base Solver (`solvers/base_solver.py`)
Abstract class that all solvers inherit from:
- Automatic timing
- Schedule validation
- Statistics computation
- Common interface

## Development Status

✅ **Completed:**
- Data loading infrastructure
- Utility functions
- Base solver framework

🚧 **In Progress:**
- Solver implementations

📋 **Planned:**
- Execution scripts
- Visualization tools
- Batch processing

## Next Steps

1. Implement Greedy Solver (fastest baseline)
2. Implement CSP Solver (optimal solutions)
3. Implement additional algorithms
4. Add visualization tools
5. Create comparison scripts

## Contributing

When adding a new solver:
1. Create `src/solvers/your_solver.py`
2. Inherit from `BaseSolver`
3. Implement `solve()` method
4. Update `src/solvers/__init__.py`

## References

- OR-Library: http://people.brunel.ac.uk/~mastjjb/jeb/info.html
- Instance sources: Adams et al., Fisher & Thompson, Lawrence, etc.