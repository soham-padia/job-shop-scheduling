"""
Quick test script for Genetic Algorithm Solver
Run from project root: python test_ga.py
"""

from src.data_loader import get_instance
from src.solvers.ga_solver import GASolver

# Test on abz5 instance
print("Loading instance abz5 (10 jobs x 10 machines)...")
instance = get_instance('abz5', './data')

print(f"Instance: {instance}")
print(f"Total operations: {sum(len(instance.jobs[j]) for j in range(instance.num_jobs))}")

# Create and run solver
# Parameters: population_size, generations, mutation_rate, crossover_rate
solver = GASolver(instance, population_size=100, generations=200, 
                  mutation_rate=0.1, crossover_rate=0.8)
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
    print(f"Best found at generation: {result['best_generation'] + 1}")
    
    # Print detailed schedule
    solver.print_solution_details()
else:
    print(f"✗✗✗ Solution is INVALID: {result['validation_message']} ✗✗✗")