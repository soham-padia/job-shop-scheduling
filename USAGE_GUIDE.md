# Job Shop Scheduling Solver - Usage Guide

## 🚀 Quick Start

### Run a Single Solver

```bash
# Run CSP solver on abz5
python scripts/run_solver.py --instance abz5 --solver csp

# Run Greedy solver on ft06
python scripts/run_solver.py -i ft06 -s greedy

# Run DP solver on la01
python scripts/run_solver.py -i la01 -s dp

# Run GA solver with custom parameters
python scripts/run_solver.py -i abz5 -s ga --ga-population 150 --ga-generations 300
```

### Run All Solvers (Comparison)

```bash
# Compare all 4 solvers on abz5
python scripts/run_solver.py --instance abz5 --solver all

# Compare with custom CSP time limit
python scripts/run_solver.py -i ft06 -s all --time-limit 120
```

### List Available Instances

```bash
# See all 83 benchmark instances
python scripts/run_solver.py --list
```

## 📋 Command-Line Options

```
Required Arguments:
  -i, --instance      Instance name (e.g., abz5, ft06, la01)
  -s, --solver        Solver to use: greedy, dp, ga, csp, or all

Optional Arguments:
  --list              List all available instances
  --time-limit        Time limit for CSP solver in seconds (default: 60)
  --ga-population     Population size for GA (default: 100)
  --ga-generations    Number of generations for GA (default: 200)
  --quiet             Minimal output (just results)
  -h, --help          Show help message
```

## 🎯 Solver Selection Guide

### When to Use Each Solver

**Greedy** - Use when:
- Need instant results (< 1ms)
- Prototyping or quick testing
- Speed is critical, quality is secondary
```bash
python scripts/run_solver.py -i abz5 -s greedy
```

**DP (Dynamic Programming)** - Use when:
- Want better quality than greedy
- Still need fast results (< 1ms)
- Prefer deterministic results
```bash
python scripts/run_solver.py -i abz5 -s dp
```

**GA (Genetic Algorithm)** - Use when:
- Have time budget (1-5s)
- Want to explore different solutions
- Can tolerate some variability
- Want to tune parameters
```bash
python scripts/run_solver.py -i abz5 -s ga --ga-population 150 --ga-generations 300
```

**CSP (Constraint Satisfaction)** - Use when:
- Need optimal or near-optimal solution
- Have time budget (0.5-60s)
- Want proven quality bounds
- Production scheduling
```bash
python scripts/run_solver.py -i abz5 -s csp --time-limit 60
```

## 📊 Example Workflows

### Workflow 1: Quick Testing
```bash
# Test greedy on small instance
python scripts/run_solver.py -i ft06 -s greedy

# Compare all solvers on small instance
python scripts/run_solver.py -i ft06 -s all
```

### Workflow 2: Production Scheduling
```bash
# Run CSP with longer time limit for better quality
python scripts/run_solver.py -i abz5 -s csp --time-limit 300

# Compare CSP vs DP
python scripts/run_solver.py -i abz5 -s dp
python scripts/run_solver.py -i abz5 -s csp
```

### Workflow 3: Algorithm Tuning
```bash
# Test GA with different parameters
python scripts/run_solver.py -i abz5 -s ga --ga-population 50 --ga-generations 100
python scripts/run_solver.py -i abz5 -s ga --ga-population 150 --ga-generations 300
python scripts/run_solver.py -i abz5 -s ga --ga-population 200 --ga-generations 500
```

### Workflow 4: Benchmark Testing
```bash
# Test on different instance sizes
python scripts/run_solver.py -i ft06 -s all    # 6x6 (small)
python scripts/run_solver.py -i abz5 -s all    # 10x10 (medium)
python scripts/run_solver.py -i abz7 -s all    # 20x15 (large)
```

## 📈 Expected Results

### Small Instance (ft06: 6×6)
```
Solver    Makespan    Time        Status
----------------------------------------
Greedy    ~60         0.0001s     Valid
DP        ~58         0.0001s     Valid
GA        ~55-60      0.5-1s      Valid
CSP       55          0.01s       Optimal ⭐
```

### Medium Instance (abz5: 10×10)
```
Solver    Makespan    Time        Status
----------------------------------------
Greedy    1467        0.0001s     Valid
DP        1400-1450   0.0001s     Valid
GA        1300-1500   1-3s        Variable
CSP       1234        0.5s        Optimal ⭐
```

### Large Instance (abz7: 20×15)
```
Solver    Makespan    Time        Status
----------------------------------------
Greedy    ~700        0.0002s     Valid
DP        ~680        0.0002s     Valid
GA        ~660-700    5-10s       Variable
CSP       ~656        5-60s       Optimal/Near-optimal
```

## 🔧 Troubleshooting

### Instance Not Found
```bash
# List all instances first
python scripts/run_solver.py --list

# Use exact name from list
python scripts/run_solver.py -i abz5 -s greedy
```

### CSP Taking Too Long
```bash
# Reduce time limit
python scripts/run_solver.py -i abz5 -s csp --time-limit 10

# Or use faster solver
python scripts/run_solver.py -i abz5 -s dp
```

### GA Not Converging
```bash
# Increase population and generations
python scripts/run_solver.py -i abz5 -s ga --ga-population 200 --ga-generations 500
```

## 💡 Pro Tips

1. **Start small**: Test on `ft06` first, then scale up
2. **Use `--quiet`**: For scripting and automation
3. **Compare with `all`**: See all solvers side-by-side
4. **Tune GA**: Larger population = better quality, more time
5. **CSP time limit**: Start with 60s, increase if needed

## 📂 Output

Results are printed to console. For saving results, use:
```bash
python scripts/run_solver.py -i abz5 -s all > results/abz5_comparison.txt
```