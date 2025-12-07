"""
Flexible solver runner for Job Shop Scheduling.

Usage:
    python scripts/run_solver.py --instance abz5 --solver csp
    python scripts/run_solver.py -i ft06 -s greedy
    python scripts/run_solver.py -i abz5 -s all  # Run all solvers
    python scripts/run_solver.py --list  # List available instances
"""

import sys
import os
import argparse

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.data_loader import get_instance, load_all_instances
from src.solvers.greedy_solver import GreedySolver
from src.solvers.dp_solver import DPSolver
from src.solvers.ga_solver import GASolver
from src.solvers.csp_solver import CSPSolver
from src.utils import compute_lower_bound


def list_instances():
    """List all available instances."""
    instances = load_all_instances('./data')
    
    print(f"\n{'='*70}")
    print(f"AVAILABLE INSTANCES ({len(instances)} total)")
    print(f"{'='*70}\n")
    
    # Group by prefix
    groups = {}
    for name in sorted(instances.keys()):
        prefix = ''.join(c for c in name if c.isalpha())
        if prefix not in groups:
            groups[prefix] = []
        groups[prefix].append(name)
    
    for prefix in sorted(groups.keys()):
        print(f"{prefix.upper():8s}: {', '.join(groups[prefix])}")
    
    print(f"\n{'='*70}\n")


def run_single_solver(instance_name, solver_name, time_limit=60, 
                     ga_pop=100, ga_gen=200, verbose=True):
    """
    Run a single solver on an instance.
    
    Args:
        instance_name: Name of instance (e.g., 'abz5')
        solver_name: Solver to use ('greedy', 'dp', 'ga', 'csp')
        time_limit: Time limit for CSP solver (seconds)
        ga_pop: Population size for GA
        ga_gen: Generations for GA
        verbose: Print detailed output
    
    Returns:
        Result dictionary
    """
    # Load instance
    try:
        instance = get_instance(instance_name, './data')
    except ValueError as e:
        print(f"Error: {e}")
        return None
    
    if verbose:
        print(f"\n{'='*70}")
        print(f"RUNNING: {solver_name.upper()} on {instance_name}")
        print(f"{'='*70}")
        print(f"Instance: {instance}")
        print(f"Total operations: {sum(len(instance.jobs[j]) for j in range(instance.num_jobs))}")
        lb = compute_lower_bound(instance)
        print(f"Lower bound: {lb}")
        print(f"{'='*70}\n")
    
    # Create solver
    solver_map = {
        'greedy': lambda: GreedySolver(instance),
        'dp': lambda: DPSolver(instance),
        'ga': lambda: GASolver(instance, population_size=ga_pop, generations=ga_gen),
        'csp': lambda: CSPSolver(instance, time_limit=time_limit)
    }
    
    if solver_name not in solver_map:
        print(f"Error: Unknown solver '{solver_name}'")
        print(f"Available: greedy, dp, ga, csp")
        return None
    
    solver = solver_map[solver_name]()
    
    # Solve
    result = solver.run()
    
    # Print summary
    if verbose:
        solver.print_summary()
        
        print(f"\n{'='*70}")
        print(f"VALIDATION RESULTS")
        print(f"{'='*70}")
        if result['valid']:
            print(f"✓ Solution is VALID")
            print(f"  ✓ Job precedence satisfied")
            print(f"  ✓ Machine capacity satisfied")
            print(f"  ✓ All operations scheduled")
        else:
            print(f"✗ Solution is INVALID")
            print(f"  Error: {result['validation_message']}")
        
        if result.get('statistics'):
            stats = result['statistics']
            print(f"\n{'='*70}")
            print(f"STATISTICS")
            print(f"{'='*70}")
            print(f"Makespan:        {result['makespan']}")
            print(f"Total work:      {stats['total_work']}")
            print(f"Utilization:     {stats['utilization']:.1f}%")
            print(f"Max machine:     {stats['max_machine_load']}")
            print(f"Min machine:     {stats['min_machine_load']}")
            print(f"Gap from LB:     {100*(result['makespan']-lb)/lb:.1f}%")
        
        print(f"\n{'='*70}\n")
    
    return result


def run_all_solvers(instance_name, time_limit=60, ga_pop=100, ga_gen=200):
    """
    Run all solvers on an instance and compare.
    
    Args:
        instance_name: Name of instance
        time_limit: Time limit for CSP
        ga_pop: Population size for GA
        ga_gen: Generations for GA
    
    Returns:
        Dictionary of results
    """
    results = {}
    
    print(f"\n{'='*80}")
    print(f"RUNNING ALL SOLVERS ON: {instance_name}")
    print(f"{'='*80}\n")
    
    # Load instance
    try:
        instance = get_instance(instance_name, './data')
    except ValueError as e:
        print(f"Error: {e}")
        return None
    
    print(f"Instance: {instance}")
    print(f"Total operations: {sum(len(instance.jobs[j]) for j in range(instance.num_jobs))}")
    lb = compute_lower_bound(instance)
    print(f"Lower bound: {lb}\n")
    
    # Run each solver
    solvers_config = [
        ('greedy', GreedySolver(instance)),
        ('dp', DPSolver(instance)),
        ('ga', GASolver(instance, population_size=ga_pop, generations=ga_gen)),
        ('csp', CSPSolver(instance, time_limit=time_limit))
    ]
    
    for name, solver in solvers_config:
        print(f"\n{'-'*80}")
        print(f"Running {name.upper()}...")
        print(f"{'-'*80}")
        results[name] = solver.run()
    
    # Comparison table
    print(f"\n{'='*80}")
    print(f"COMPARISON SUMMARY")
    print(f"{'='*80}\n")
    
    print(f"{'Solver':<12} {'Makespan':<12} {'Time (s)':<12} {'Valid':<10} {'Gap from LB':<12}")
    print(f"{'-'*80}")
    
    for name in ['greedy', 'dp', 'ga', 'csp']:
        r = results[name]
        valid_mark = '✓' if r['valid'] else '✗'
        gap = 100 * (r['makespan'] - lb) / lb if r['makespan'] else 0
        print(f"{name.upper():<12} {r['makespan']:<12} {r['time']:<12.4f} "
              f"{valid_mark:<10} {gap:<12.1f}%")
    
    # Find best
    valid_results = {k: v for k, v in results.items() if v['valid']}
    if valid_results:
        best = min(valid_results.items(), key=lambda x: x[1]['makespan'])
        fastest = min(valid_results.items(), key=lambda x: x[1]['time'])
        
        print(f"\n{'-'*80}")
        print(f"Best Quality: {best[0].upper()} (makespan={best[1]['makespan']})")
        print(f"Fastest:      {fastest[0].upper()} (time={fastest[1]['time']:.4f}s)")
        print(f"{'-'*80}\n")
    
    return results


def main():
    parser = argparse.ArgumentParser(
        description='Run job shop scheduling solvers',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python scripts/run_solver.py -i abz5 -s csp
  python scripts/run_solver.py -i ft06 -s greedy
  python scripts/run_solver.py -i abz5 -s all
  python scripts/run_solver.py --list
        """
    )
    
    parser.add_argument('-i', '--instance', type=str,
                       help='Instance name (e.g., abz5, ft06, la01)')
    parser.add_argument('-s', '--solver', type=str,
                       choices=['greedy', 'dp', 'ga', 'csp', 'all'],
                       help='Solver to use (greedy, dp, ga, csp, or all)')
    parser.add_argument('--list', action='store_true',
                       help='List all available instances')
    parser.add_argument('--time-limit', type=int, default=60,
                       help='Time limit for CSP solver (default: 60s)')
    parser.add_argument('--ga-population', type=int, default=100,
                       help='Population size for GA (default: 100)')
    parser.add_argument('--ga-generations', type=int, default=200,
                       help='Generations for GA (default: 200)')
    parser.add_argument('--quiet', action='store_true',
                       help='Minimal output')
    
    args = parser.parse_args()
    
    # List instances
    if args.list:
        list_instances()
        return
    
    # Validate arguments
    if not args.instance or not args.solver:
        parser.print_help()
        print("\nError: --instance and --solver are required (or use --list)")
        sys.exit(1)
    
    # Run solver(s)
    verbose = not args.quiet
    
    if args.solver == 'all':
        run_all_solvers(args.instance, 
                       time_limit=args.time_limit,
                       ga_pop=args.ga_population,
                       ga_gen=args.ga_generations)
    else:
        run_single_solver(args.instance, args.solver,
                         time_limit=args.time_limit,
                         ga_pop=args.ga_population,
                         ga_gen=args.ga_generations,
                         verbose=verbose)


if __name__ == "__main__":
    main()