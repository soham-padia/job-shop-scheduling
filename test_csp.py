"""
Quick test script for CSP Solver
Run from project root: python test_csp.py
"""

from src.data_loader import get_instance
from src.solvers.csp_solver import CSPSolver

# Test on abz5 instance
print("Loading instance abz5 (10 jobs x 10 machines)...")
instance = get_instance('abz5', './data')

print(f"Instance: {instance}")
print(f"Total operations: {sum(len(instance.jobs[j]) for j in range(instance.num_jobs))}")

# Create solver with 60 second time limit
solver = CSPSolver(instance, time_limit=60)

# Solve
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
    
    # Print detailed schedule
    solver.print_solution_details()
else:
    print(f"✗✗✗ Solution is INVALID: {result['validation_message']} ✗✗✗")