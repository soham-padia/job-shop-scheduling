"""
Create visualizations for job shop scheduling solutions.

Usage:
    python scripts/visualize.py --instance abz5 --solver csp
    python scripts/visualize.py -i ft06 -s greedy -o results/ft06_greedy.png
    python scripts/visualize.py -i abz5 --compare greedy dp csp
"""

import sys
import os
import argparse

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.data_loader import get_instance
from src.solvers.greedy_solver import GreedySolver
from src.solvers.dp_solver import DPSolver
from src.solvers.ga_solver import GASolver
from src.solvers.csp_solver import CSPSolver
from src.visualizer import create_gantt_chart, create_solver_comparison_chart


def visualize_single(instance_name, solver_name, output_file=None):
    """
    Create Gantt chart for a single solver solution.
    
    Args:
        instance_name: Instance to solve
        solver_name: Solver to use
        output_file: Where to save chart
    """
    # Load instance
    instance = get_instance(instance_name, './data')
    
    print(f"Solving {instance_name} with {solver_name.upper()}...")
    
    # Create solver
    if solver_name == 'greedy':
        solver = GreedySolver(instance)
    elif solver_name == 'dp':
        solver = DPSolver(instance)
    elif solver_name == 'ga':
        solver = GASolver(instance, population_size=100, generations=200)
    elif solver_name == 'csp':
        solver = CSPSolver(instance, time_limit=60)
    else:
        print(f"Unknown solver: {solver_name}")
        return
    
    # Solve
    result = solver.run()
    
    if not result['valid']:
        print(f"⚠️  Solution is invalid: {result['validation_message']}")
        print("Gantt chart may show constraint violations")
    
    # Create chart
    if not output_file:
        output_file = f"results/{instance_name}_{solver_name}_gantt.png"
    
    title = f"{solver_name.upper()} Solution - {instance_name} (Makespan: {result['makespan']})"
    create_gantt_chart(result['schedule'], instance, title=title, 
                      output_file=output_file, show_plot=True)
    
    print(f"✓ Gantt chart saved to: {output_file}")


def visualize_comparison(instance_name, solver_names, output_file=None):
    """
    Create comparison chart for multiple solvers.
    
    Args:
        instance_name: Instance to solve
        solver_names: List of solver names
        output_file: Where to save chart
    """
    # Load instance
    instance = get_instance(instance_name, './data')
    
    print(f"Running {len(solver_names)} solvers on {instance_name}...")
    
    results = {}
    
    for solver_name in solver_names:
        print(f"  Running {solver_name.upper()}...", end=' ')
        
        # Create solver
        if solver_name == 'greedy':
            solver = GreedySolver(instance)
        elif solver_name == 'dp':
            solver = DPSolver(instance)
        elif solver_name == 'ga':
            solver = GASolver(instance, population_size=100, generations=200)
        elif solver_name == 'csp':
            solver = CSPSolver(instance, time_limit=60)
        else:
            print(f"Unknown!")
            continue
        
        # Solve
        result = solver.run()
        results[solver_name] = result
        
        valid_mark = '✓' if result['valid'] else '✗'
        print(f"{valid_mark} Makespan={result['makespan']}")
    
    # Create comparison chart
    if not output_file:
        solvers_str = '_'.join(solver_names)
        output_file = f"results/{instance_name}_comparison_{solvers_str}.png"
    
    create_solver_comparison_chart(results, instance_name, 
                                   output_file=output_file, show_plot=True)
    
    print(f"✓ Comparison chart saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description='Create visualizations for job shop scheduling',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Single solver Gantt chart
  python scripts/visualize.py -i abz5 -s csp
  
  # Compare multiple solvers
  python scripts/visualize.py -i abz5 --compare greedy dp csp
  
  # Save to specific file
  python scripts/visualize.py -i ft06 -s greedy -o results/my_chart.png
        """
    )
    
    parser.add_argument('-i', '--instance', type=str, required=True,
                       help='Instance name (e.g., abz5, ft06)')
    parser.add_argument('-s', '--solver', type=str,
                       choices=['greedy', 'dp', 'ga', 'csp'],
                       help='Single solver to visualize')
    parser.add_argument('--compare', nargs='+',
                       choices=['greedy', 'dp', 'ga', 'csp'],
                       help='Compare multiple solvers')
    parser.add_argument('-o', '--output', type=str,
                       help='Output file path (.png)')
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.solver and args.compare:
        print("Error: Use --solver OR --compare, not both")
        sys.exit(1)
    
    if not args.solver and not args.compare:
        print("Error: Specify --solver or --compare")
        parser.print_help()
        sys.exit(1)
    
    # Create results directory
    os.makedirs('results', exist_ok=True)
    
    # Run visualization
    if args.solver:
        visualize_single(args.instance, args.solver, args.output)
    elif args.compare:
        visualize_comparison(args.instance, args.compare, args.output)


if __name__ == "__main__":
    main()