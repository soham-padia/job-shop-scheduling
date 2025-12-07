"""
Comparison test: CSP vs Greedy Solver
Run from project root: python test_comparison.py
"""

from src.data_loader import get_instance
from src.solvers.csp_solver import CSPSolver
from src.solvers.greedy_solver import GreedySolver

# Test instance
instance_name = 'abz5'
print(f"{'='*70}")
print(f"SOLVER COMPARISON: {instance_name}")
print(f"{'='*70}\n")

# Load instance
instance = get_instance(instance_name, './data')
print(f"Instance: {instance}")
print(f"Total operations: {sum(len(instance.jobs[j]) for j in range(instance.num_jobs))}\n")

# ============================================================================
# GREEDY SOLVER
# ============================================================================
print("\n" + "="*70)
print("RUNNING GREEDY SOLVER")
print("="*70)

greedy = GreedySolver(instance)
greedy_result = greedy.run()

# ============================================================================
# CSP SOLVER
# ============================================================================
print("\n" + "="*70)
print("RUNNING CSP SOLVER")
print("="*70)

csp = CSPSolver(instance, time_limit=60)
csp_result = csp.run()

# ============================================================================
# COMPARISON
# ============================================================================
print("\n" + "="*70)
print("COMPARISON SUMMARY")
print("="*70 + "\n")

print(f"{'Metric':<20} {'Greedy':<15} {'CSP':<15} {'Winner':<15}")
print("-" * 70)

# Makespan
greedy_ms = greedy_result['makespan']
csp_ms = csp_result['makespan']
ms_winner = 'CSP' if csp_ms < greedy_ms else ('Greedy' if greedy_ms < csp_ms else 'Tie')
print(f"{'Makespan':<20} {greedy_ms:<15} {csp_ms:<15} {ms_winner:<15}")

# Time
greedy_time = greedy_result['time']
csp_time = csp_result['time']
time_winner = 'Greedy' if greedy_time < csp_time else 'CSP'
print(f"{'Solve Time (s)':<20} {greedy_time:<15.4f} {csp_time:<15.4f} {time_winner:<15}")

# Validity
greedy_valid = '✓ Valid' if greedy_result['valid'] else '✗ Invalid'
csp_valid = '✓ Valid' if csp_result['valid'] else '✗ Invalid'
print(f"{'Validity':<20} {greedy_valid:<15} {csp_valid:<15}")

# Optimality
greedy_opt = 'Heuristic' if greedy_result['status'] == 'FEASIBLE' else greedy_result['status']
csp_opt = csp_result['status']
print(f"{'Status':<20} {greedy_opt:<15} {csp_opt:<15}")

print("\n" + "-" * 70)

# Quality vs Speed tradeoff
if csp_ms < greedy_ms:
    improvement = 100 * (greedy_ms - csp_ms) / greedy_ms
    speedup = csp_time / greedy_time
    print(f"\n📊 CSP Quality: {improvement:.1f}% better makespan")
    print(f"⏱️  CSP Cost: {speedup:.1f}x slower")
elif greedy_ms < csp_ms:
    gap = 100 * (csp_ms - greedy_ms) / csp_ms
    speedup = csp_time / greedy_time
    print(f"\n⚡ Greedy Speed: {speedup:.1f}x faster")
    print(f"📊 Greedy Gap: {gap:.1f}% worse than CSP")
else:
    speedup = csp_time / greedy_time
    print(f"\n🎯 Both found same makespan!")
    print(f"⚡ Greedy was {speedup:.1f}x faster")

print("\n" + "="*70)
print("DETAILED RESULTS")
print("="*70 + "\n")

print("Greedy Statistics:")
if greedy_result.get('statistics'):
    stats = greedy_result['statistics']
    print(f"  Utilization: {stats['utilization']:.1f}%")
    print(f"  Total work: {stats['total_work']}")
    print(f"  Max machine load: {stats['max_machine_load']}")

print("\nCSP Statistics:")
if csp_result.get('statistics'):
    stats = csp_result['statistics']
    print(f"  Utilization: {stats['utilization']:.1f}%")
    print(f"  Total work: {stats['total_work']}")
    print(f"  Max machine load: {stats['max_machine_load']}")

print("\n" + "="*70 + "\n")