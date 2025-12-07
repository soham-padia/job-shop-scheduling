"""
Comprehensive comparison: Greedy vs DP vs GA vs CSP
Run from project root: python test_all_solvers.py
"""

from src.data_loader import get_instance
from src.solvers.greedy_solver import GreedySolver
from src.solvers.dp_solver import DPSolver
from src.solvers.ga_solver import GASolver
from src.solvers.csp_solver import CSPSolver

# Test instance
instance_name = 'abz5'
print(f"{'='*85}")
print(f"COMPREHENSIVE SOLVER COMPARISON: {instance_name}")
print(f"{'='*85}\n")

# Load instance
instance = get_instance(instance_name, './data')
print(f"Instance: {instance}")
print(f"Total operations: {sum(len(instance.jobs[j]) for j in range(instance.num_jobs))}\n")

# ============================================================================
# RUN ALL SOLVERS
# ============================================================================
results = {}

print("\n" + "="*85)
print("1. GREEDY SOLVER (Fast Heuristic)")
print("="*85)
greedy = GreedySolver(instance)
results['greedy'] = greedy.run()

print("\n" + "="*85)
print("2. DYNAMIC PROGRAMMING SOLVER (Priority-based)")
print("="*85)
dp = DPSolver(instance)
results['dp'] = dp.run()

print("\n" + "="*85)
print("3. GENETIC ALGORITHM SOLVER (Evolutionary)")
print("="*85)
ga = GASolver(instance, population_size=100, generations=200)
results['ga'] = ga.run()

print("\n" + "="*85)
print("4. CSP SOLVER (Constraint Optimization)")
print("="*85)
csp = CSPSolver(instance, time_limit=60)
results['csp'] = csp.run()

# ============================================================================
# COMPARISON TABLE
# ============================================================================
print("\n" + "="*85)
print("COMPARISON SUMMARY")
print("="*85 + "\n")

solvers = ['greedy', 'dp', 'ga', 'csp']
solver_names = ['Greedy', 'DP', 'GA', 'CSP']

print(f"{'Metric':<20} {'Greedy':<15} {'DP':<15} {'GA':<15} {'CSP':<15} {'Best'}")
print("-" * 85)

# Makespan
makespans = {s: results[s]['makespan'] for s in solvers}
best_makespan = min(makespans.values())
best_solver = [solver_names[i] for i, s in enumerate(solvers) if makespans[s] == best_makespan][0]
print(f"{'Makespan':<20} {makespans['greedy']:<15} {makespans['dp']:<15} "
      f"{makespans['ga']:<15} {makespans['csp']:<15} {best_solver}")

# Solve Time
times = {s: results[s]['time'] for s in solvers}
fastest = min(times.values())
fastest_solver = [solver_names[i] for i, s in enumerate(solvers) if times[s] == fastest][0]
print(f"{'Solve Time (s)':<20} {times['greedy']:<15.4f} {times['dp']:<15.4f} "
      f"{times['ga']:<15.4f} {times['csp']:<15.4f} {fastest_solver}")

# Validity
validity = {s: '✓' if results[s]['valid'] else '✗' for s in solvers}
print(f"{'Validity':<20} {validity['greedy']:<15} {validity['dp']:<15} "
      f"{validity['ga']:<15} {validity['csp']:<15} All Valid")

# Status
statuses = {s: results[s]['status'] for s in solvers}
print(f"{'Status':<20} {statuses['greedy']:<15} {statuses['dp']:<15} "
      f"{statuses['ga']:<15} {statuses['csp']:<15}")

# Utilization
if results['greedy'].get('statistics'):
    utils = {s: results[s]['statistics']['utilization'] for s in solvers}
    print(f"{'Utilization (%)':<20} {utils['greedy']:<15.1f} {utils['dp']:<15.1f} "
          f"{utils['ga']:<15.1f} {utils['csp']:<15.1f}")

print("\n" + "-" * 85)

# ============================================================================
# DETAILED ANALYSIS
# ============================================================================
print("\n" + "="*85)
print("DETAILED ANALYSIS")
print("="*85 + "\n")

# Quality comparison
print("📊 Solution Quality (Makespan):")
sorted_by_quality = sorted(solvers, key=lambda s: makespans[s])
for i, s in enumerate(sorted_by_quality):
    name = solver_names[solvers.index(s)]
    gap = 100 * (makespans[s] - best_makespan) / best_makespan
    if gap == 0:
        print(f"  {i+1}. {name:8s}: {makespans[s]:5d} units ⭐ BEST QUALITY")
    else:
        print(f"  {i+1}. {name:8s}: {makespans[s]:5d} units (+{gap:.1f}% gap)")

print(f"\n⚡ Speed Comparison:")
sorted_by_speed = sorted(solvers, key=lambda s: times[s])
for i, s in enumerate(sorted_by_speed):
    name = solver_names[solvers.index(s)]
    speedup = times[s] / fastest
    if times[s] == fastest:
        print(f"  {i+1}. {name:8s}: {times[s]:.4f}s ⚡ FASTEST")
    else:
        print(f"  {i+1}. {name:8s}: {times[s]:.4f}s ({speedup:.1f}x slower)")

# Quality vs Speed tradeoff
print(f"\n🎯 Quality vs Speed Trade-offs:")
for s, name in zip(solvers, solver_names):
    gap = 100 * (makespans[s] - best_makespan) / best_makespan
    speedup = times[s] / fastest
    print(f"  {name:8s}: {times[s]*1000:7.2f}ms, {makespans[s]:4d} units "
          f"(+{gap:4.1f}% gap, {speedup:.1f}x time)")

# Algorithm characteristics
print(f"\n🔍 Algorithm Characteristics:")
print(f"  Greedy:  Constructive heuristic, deterministic, no search")
print(f"  DP:      Priority-based with subproblem optimization")
print(f"  GA:      Population-based metaheuristic, stochastic search")
print(f"  CSP:     Systematic constraint-based optimization")

# Recommendations
print(f"\n💡 Usage Recommendations:")
print(f"  • Real-time systems (< 1ms):         Use GREEDY")
print(f"  • Interactive apps (< 100ms):        Use DP or GREEDY")
print(f"  • Batch processing (seconds):        Use GA or CSP")
print(f"  • Need optimality proof:             Use CSP only")
print(f"  • Large instances (1000+ ops):       Use GA (scales better than CSP)")
print(f"  • Want to tune performance:          Use GA (many parameters)")

# Best solver analysis
print(f"\n🏆 Winner Analysis:")
quality_winner = solver_names[solvers.index(sorted_by_quality[0])]
speed_winner = solver_names[solvers.index(sorted_by_speed[0])]
print(f"  Best Quality: {quality_winner} ({best_makespan} units)")
print(f"  Fastest:      {speed_winner} ({fastest*1000:.2f}ms)")

# Find best balanced
balanced_scores = {}
for s in solvers:
    # Normalize and combine (lower is better)
    norm_quality = (makespans[s] - best_makespan) / best_makespan
    norm_speed = (times[s] - fastest) / fastest
    balanced_scores[s] = norm_quality + norm_speed

best_balanced = min(balanced_scores.keys(), key=lambda s: balanced_scores[s])
print(f"  Best Balanced: {solver_names[solvers.index(best_balanced)]} "
      f"(quality+speed tradeoff)")

print("\n" + "="*85 + "\n")