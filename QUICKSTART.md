# Job Shop Scheduling - Quick Reference

## 🚀 Installation

```bash
pip install -r requirements.txt
```

## ⚡ 30-Second Start

```bash
# Run best solver on standard instance
python scripts/run_solver.py -i abz5 -s csp

# Compare all solvers
python scripts/run_solver.py -i abz5 -s all

# Create visualization
python scripts/visualize.py -i abz5 -s csp
```

## 📋 Common Commands

### Run Single Solver
```bash
python scripts/run_solver.py -i <instance> -s <solver>

# Examples:
python scripts/run_solver.py -i abz5 -s greedy
python scripts/run_solver.py -i ft06 -s csp
python scripts/run_solver.py -i la01 -s dp
```

### Compare Solvers
```bash
python scripts/run_solver.py -i <instance> -s all

# Or use old test scripts:
python test_all_solvers.py  # Compare all 4 on abz5
```

### Batch Testing
```bash
python scripts/run_batch.py --preset <preset> -s <solvers>

# Examples:
python scripts/run_batch.py --preset small -s all
python scripts/run_batch.py --preset abz -s greedy csp
python scripts/run_batch.py -i abz5 abz6 abz7 -s all -o results/my_batch.csv
```

### Visualization
```bash
# Single solver Gantt chart
python scripts/visualize.py -i <instance> -s <solver>

# Compare multiple solvers
python scripts/visualize.py -i <instance> --compare greedy dp csp
```

### Analysis
```bash
# Generate and analyze results
python scripts/analyze_results.py --generate --instances abz5 ft06 --solvers all

# Analyze existing results
python scripts/analyze_results.py --input results/batch.csv

# Export to Excel
python scripts/analyze_results.py --input results/batch.csv --excel results/report.xlsx
```

## 🎯 Solver Quick Reference

| Command | Speed | Quality | Use For |
|---------|-------|---------|---------|
| `-s greedy` | ⚡⚡⚡ 0.1ms | Good | Real-time |
| `-s dp` | ⚡⚡ 0.1ms | Better | Interactive |
| `-s ga` | ⚡ 1-5s | Variable | Exploration |
| `-s csp` | 🐢 0.5-60s | Best ⭐ | Production |

## 📊 Instance Presets

```bash
--preset small    # ft06, ft10 (quick testing)
--preset medium   # abz5, abz6, la01, la02
--preset large    # abz7, abz8, la21, la22
--preset abz      # All abz instances (5-9)
--preset ft       # All Fisher-Thompson (ft06, ft10, ft20)
--preset la       # First 10 Lawrence instances
```

## 📂 Project Structure

```
jobshop_scheduling/
├── src/
│   ├── data_loader.py       # Load instances
│   ├── utils.py             # Utilities
│   ├── visualizer.py        # Gantt charts
│   └── solvers/
│       ├── greedy_solver.py
│       ├── dp_solver.py
│       ├── ga_solver.py
│       └── csp_solver.py
├── scripts/
│   ├── run_solver.py        # Single run CLI
│   ├── run_batch.py         # Batch testing
│   ├── visualize.py         # Create charts
│   └── analyze_results.py   # Analysis & export
├── data/                    # 83 benchmark instances
└── results/                 # Output directory
```

## 🔧 Useful Flags

```bash
--list                  # List all instances
--quiet                 # Minimal output
--time-limit 120        # CSP time limit (seconds)
--ga-population 150     # GA population size
--ga-generations 300    # GA generations
-o results/my_file.csv  # Save results
```

## 💡 Workflows

### Quick Test
```bash
python scripts/run_solver.py -i ft06 -s all
```

### Production Run
```bash
python scripts/run_solver.py -i abz5 -s csp --time-limit 300
python scripts/visualize.py -i abz5 -s csp -o results/production_schedule.png
```

### Benchmark Suite
```bash
python scripts/run_batch.py --preset abz -s all -o results/abz_benchmark.csv
python scripts/analyze_results.py --input results/abz_benchmark.csv --excel results/abz_report.xlsx
```

### Algorithm Comparison
```bash
python scripts/visualize.py -i abz5 --compare greedy dp csp -o results/comparison.png
```

## 🆘 Troubleshooting

**"Instance not found"**
```bash
python scripts/run_solver.py --list  # See all instances
```

**"Module not found"**
```bash
pip install -r requirements.txt  # Reinstall dependencies
```

**CSP too slow**
```bash
python scripts/run_solver.py -i abz5 -s csp --time-limit 10  # Reduce limit
# Or use: -s dp  # Faster alternative
```

**Want to see detailed output**
```bash
python test_csp.py  # Use old test scripts for verbose output
```

## 📈 Expected Performance (abz5)

```
Solver    Makespan    Time        Quality
-----------------------------------------
Greedy    1467        0.0001s     Baseline
DP        1400        0.0001s     +4.6% better
GA        1300-1500   1-3s        Variable
CSP       1234        0.5s        Optimal ⭐
```