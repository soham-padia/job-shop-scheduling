"""
Quick test script for Greedy Solver
Run from project root: python test_greedy.py
"""

from src.data_loader import get_instance
from src.solvers.greedy_solver import GreedySolver

# Test on abz5 instance
print("Loading instance abz5 (10 jobs x 10 machines)...")
instance = get_instance('abz5', './data')

print(f"Instance: {instance}")
print(f"Total operations: {sum(len(instance.jobs[j]) for j in range(instance.num_jobs))}")

# Create and run solver
solver = GreedySolver(instance)
result = solver.run()

# Print summary
solver.print_summary()

# Validate
if result['valid']:
    print("✓✓✓ Solution is VALID - All constraints satisfied! ✓✓✓")
    print(f"  ✓ Job precedence: Operations within each job are sequential")
    print(f"  ✓ Machine capacity: No overlaps on any machine")
    print(f"  ✓ All operations scheduled")
    print(f"\nMakespan: {result['makespan']}")
    print(f"Solve time: {result['time']:.4f}s")
    
    # Print detailed schedule
    solver.print_solution_details()
else:
    print(f"✗✗✗ Solution is INVALID: {result['validation_message']} ✗✗✗")