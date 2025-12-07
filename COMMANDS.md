# Command Cheat Sheet

## 🎯 Most Common Commands

```bash
# Quick test on abz5 with best solver
python scripts/run_solver.py -i abz5 -s csp

# Compare all 4 solvers
python scripts/run_solver.py -i abz5 -s all

# Create Gantt chart
python scripts/visualize.py -i abz5 -s csp

# Batch test on small instances
python scripts/run_batch.py --preset small -s all -o results/test.csv
```

## 📋 All Commands Reference

### Run Single Solver
```bash
python scripts/run_solver.py -i <instance> -s <solver>

# Solvers: greedy, dp, ga, csp
# Instances: abz5, ft06, la01, etc.
```

### List Instances
```bash
python scripts/run_solver.py --list
```

### Run All Solvers (Comparison)
```bash
python scripts/run_solver.py -i <instance> -s all
```

### Batch Testing
```bash
# Using presets
python scripts/run_batch.py --preset <preset> -s <solvers>

# Presets: small, medium, large, abz, ft, la
# Or specify instances manually:
python scripts/run_batch.py -i inst1 inst2 inst3 -s greedy csp
```

### Create Gantt Chart
```bash
# Single solver
python scripts/visualize.py -i <instance> -s <solver>

# Compare solvers
python scripts/visualize.py -i <instance> --compare solver1 solver2 solver3
```

### Analyze Results
```bash
# Analyze existing CSV
python scripts/analyze_results.py --input results/batch.csv

# Generate fresh results
python scripts/analyze_results.py --generate --instances abz5 ft06 --solvers all

# Export to Excel
python scripts/analyze_results.py --input results/batch.csv --excel results/report.xlsx
```

## ⚙️ Common Options

```bash
--time-limit 120        # CSP time limit (seconds)
--ga-population 200     # GA population size
--ga-generations 500    # GA generations
-o results/file.csv     # Output file
--quiet                 # Minimal output
```

## 📦 Complete Examples

### Example 1: Quick Quality Check
```bash
python scripts/run_solver.py -i ft06 -s csp
```

### Example 2: Speed Benchmark
```bash
python scripts/run_solver.py -i abz5 -s greedy
python scripts/run_solver.py -i abz5 -s dp
python scripts/run_solver.py -i abz5 -s csp
```

### Example 3: Full Comparison with Visualization
```bash
python scripts/run_solver.py -i abz5 -s all > results/abz5_comparison.txt
python scripts/visualize.py -i abz5 --compare greedy dp csp -o results/abz5_chart.png
```

### Example 4: Benchmark Suite
```bash
python scripts/run_batch.py --preset abz -s all -o results/abz_benchmark.csv
python scripts/analyze_results.py --input results/abz_benchmark.csv --excel results/abz_report.xlsx
```

### Example 5: Custom GA Tuning
```bash
# Test different GA parameters
python scripts/run_solver.py -i abz5 -s ga --ga-population 50 --ga-generations 100
python scripts/run_solver.py -i abz5 -s ga --ga-population 150 --ga-generations 300
python scripts/run_solver.py -i abz5 -s ga --ga-population 200 --ga-generations 500
```

### Example 6: Large Instance Test
```bash
python scripts/run_solver.py -i abz7 -s csp --time-limit 300
python scripts/visualize.py -i abz7 -s csp -o results/abz7_schedule.png
```

## 🔧 Parameter Tuning Guide

### CSP Solver
```bash
--time-limit 10      # Fast, may be suboptimal
--time-limit 60      # Good balance (default)
--time-limit 300     # Best quality
```

### GA Solver
```bash
# Quick test
--ga-population 50 --ga-generations 100

# Balanced (default)
--ga-population 100 --ga-generations 200

# High quality
--ga-population 200 --ga-generations 500
```

## 📂 Output Files

### Results Directory Structure
```
results/
├── batch_YYYYMMDD_HHMMSS.csv       # Batch test results
├── generated_results.csv            # Generated results
├── abz5_comparison.png              # Comparison charts
├── abz5_csp_gantt.png              # Gantt charts
├── benchmark.csv                    # Benchmark data
└── report.xlsx                      # Excel reports
```

## 🆘 Quick Fixes

### "Instance not found"
```bash
python scripts/run_solver.py --list
# Use exact name from list
```

### "Module not found"
```bash
pip install -r requirements.txt
```

### CSP too slow
```bash
# Reduce time limit
python scripts/run_solver.py -i abz5 -s csp --time-limit 10

# Or use faster solver
python scripts/run_solver.py -i abz5 -s dp
```

### Want to see detailed output
```bash
# Use test scripts instead
python test_csp.py
python test_all_solvers.py
```

## 📊 Expected Results

### Small Instance (ft06: 6×6, 36 ops)
```
Greedy:  ~60 in 0.0001s
DP:      ~58 in 0.0001s
GA:      ~55-60 in 0.5s
CSP:     55 in 0.01s ⭐
```

### Medium Instance (abz5: 10×10, 100 ops)
```
Greedy:  1467 in 0.0001s
DP:      1400-1450 in 0.0001s
GA:      1300-1500 in 1-5s
CSP:     1234 in 0.5s ⭐
```

### Large Instance (abz7: 20×15, 300 ops)
```
Greedy:  ~700 in 0.0002s
DP:      ~680 in 0.0002s
GA:      ~660-700 in 5-10s
CSP:     ~656 in 5-60s ⭐
```

## 🎯 Recommended Workflow

### For Testing/Demo
```bash
# 1. Quick test
python scripts/run_solver.py -i ft06 -s all

# 2. Visualize
python scripts/visualize.py -i ft06 --compare greedy csp

# 3. Show results
cat results/ft06_comparison.txt
```

### For Benchmarking
```bash
# 1. Run batch test
python scripts/run_batch.py --preset small -s all -o results/benchmark.csv

# 2. Analyze
python scripts/analyze_results.py --input results/benchmark.csv

# 3. Export report
python scripts/analyze_results.py --input results/benchmark.csv --excel results/report.xlsx
```

### For Research
```bash
# 1. Test on multiple instances
python scripts/run_batch.py --preset abz -s all -o results/abz_study.csv

# 2. Create visualizations
python scripts/visualize.py -i abz5 --compare greedy dp ga csp

# 3. Statistical analysis
python scripts/analyze_results.py --input results/abz_study.csv
```

## 💡 Pro Tips

1. Start with small instances (`ft06`) for quick testing
2. Use `--preset small` for initial benchmarks
3. Save visualizations to `results/` directory
4. Use `> output.txt` to save console output
5. Check `results/` folder for all generated files
6. Use `--quiet` flag for scripting

## ✨ One-Liners

```bash
# Complete benchmark in one command
python scripts/run_batch.py --preset small -s all && python scripts/analyze_results.py --input results/batch_*.csv --excel results/report.xlsx

# Test and visualize
python scripts/run_solver.py -i abz5 -s csp && python scripts/visualize.py -i abz5 -s csp

# Compare all on one instance
python test_all_solvers.py
```