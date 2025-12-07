"""
Batch testing script for Job Shop Scheduling.

Run multiple instances with multiple solvers and save results.

Usage:
    python scripts/run_batch.py --instances abz5 abz6 abz7 --solvers greedy csp
    python scripts/run_batch.py --preset small  # Run on small instances
    python scripts/run_batch.py --preset all    # Run on all instances
    python scripts/run_batch.py --output results/batch_results.csv
"""

import sys
import os
import argparse
import json
import csv
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.data_loader import load_all_instances
from src.solvers.greedy_solver import GreedySolver
from src.solvers.dp_solver import DPSolver
from src.solvers.ga_solver import GASolver
from src.solvers.csp_solver import CSPSolver
from src.utils import compute_lower_bound


# Instance presets
PRESETS = {
    'small': ['ft06', 'ft10'],
    'medium': ['abz5', 'abz6', 'la01', 'la02'],
    'large': ['abz7', 'abz8', 'la21', 'la22'],
    'abz': ['abz5', 'abz6', 'abz7', 'abz8', 'abz9'],
    'ft': ['ft06', 'ft10', 'ft20'],
    'la': [f'la{i:02d}' for i in range(1, 11)],  # la01-la10
}


def run_batch_test(instances, solvers, time_limit=60, ga_pop=100, ga_gen=200, 
                   output_file=None):
    """
    Run batch tests on multiple instances with multiple solvers.
    
    Args:
        instances: List of instance names
        solvers: List of solver names
        time_limit: Time limit for CSP
        ga_pop: Population for GA
        ga_gen: Generations for GA
        output_file: Path to save results (CSV or JSON)
    
    Returns:
        List of result dictionaries
    """
    all_instances = load_all_instances('./data')
    
    print(f"\n{'='*80}")
    print(f"BATCH TEST")
    print(f"{'='*80}")
    print(f"Instances: {len(instances)}")
    print(f"Solvers: {', '.join(solvers)}")
    print(f"Total runs: {len(instances) * len(solvers)}")
    print(f"{'='*80}\n")
    
    results = []
    total_runs = len(instances) * len(solvers)
    current_run = 0
    
    for instance_name in instances:
        # Check if instance exists
        if instance_name not in all_instances:
            print(f"⚠️  Skipping {instance_name}: not found")
            continue
        
        instance = all_instances[instance_name]
        lb = compute_lower_bound(instance)
        
        print(f"\n{'-'*80}")
        print(f"Instance: {instance_name} ({instance.num_jobs}×{instance.num_machines})")
        print(f"Lower bound: {lb}")
        print(f"{'-'*80}")
        
        for solver_name in solvers:
            current_run += 1
            print(f"  [{current_run}/{total_runs}] Running {solver_name.upper()}...", end=' ')
            
            try:
                # Create solver
                if solver_name == 'greedy':
                    solver = GreedySolver(instance)
                elif solver_name == 'dp':
                    solver = DPSolver(instance)
                elif solver_name == 'ga':
                    solver = GASolver(instance, population_size=ga_pop, 
                                     generations=ga_gen)
                elif solver_name == 'csp':
                    solver = CSPSolver(instance, time_limit=time_limit)
                else:
                    print(f"Unknown solver: {solver_name}")
                    continue
                
                # Run solver (suppress detailed output)
                result = solver.run()
                
                # Store results
                result_data = {
                    'instance': instance_name,
                    'num_jobs': instance.num_jobs,
                    'num_machines': instance.num_machines,
                    'solver': solver_name,
                    'makespan': result['makespan'],
                    'time': result['time'],
                    'valid': result['valid'],
                    'status': result['status'],
                    'lower_bound': lb,
                    'gap_percent': 100 * (result['makespan'] - lb) / lb if result['makespan'] else None,
                    'timestamp': datetime.now().isoformat()
                }
                
                if result.get('statistics'):
                    result_data['utilization'] = result['statistics']['utilization']
                    result_data['total_work'] = result['statistics']['total_work']
                
                results.append(result_data)
                
                # Print summary
                valid_mark = '✓' if result['valid'] else '✗'
                print(f"{valid_mark} Makespan={result['makespan']}, "
                      f"Time={result['time']:.4f}s")
                
            except Exception as e:
                print(f"✗ ERROR: {str(e)}")
                results.append({
                    'instance': instance_name,
                    'solver': solver_name,
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                })
    
    # Save results
    if output_file:
        save_results(results, output_file)
        print(f"\n✓ Results saved to: {output_file}")
    
    # Print summary
    print_batch_summary(results)
    
    return results


def save_results(results, output_file):
    """
    Save results to file (CSV or JSON based on extension).
    
    Args:
        results: List of result dictionaries
        output_file: Path to output file
    """
    # Create results directory if needed
    os.makedirs(os.path.dirname(output_file) if os.path.dirname(output_file) else '.', 
                exist_ok=True)
    
    if output_file.endswith('.csv'):
        # Save as CSV
        if results:
            keys = results[0].keys()
            with open(output_file, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                writer.writerows(results)
    
    elif output_file.endswith('.json'):
        # Save as JSON
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
    
    else:
        # Default to JSON
        with open(output_file + '.json', 'w') as f:
            json.dump(results, f, indent=2)


def print_batch_summary(results):
    """Print summary of batch results."""
    print(f"\n{'='*80}")
    print(f"BATCH TEST SUMMARY")
    print(f"{'='*80}\n")
    
    # Filter successful results
    valid_results = [r for r in results if r.get('valid')]
    
    if not valid_results:
        print("No valid results to summarize")
        return
    
    # Group by solver
    by_solver = {}
    for r in valid_results:
        solver = r['solver']
        if solver not in by_solver:
            by_solver[solver] = []
        by_solver[solver].append(r)
    
    # Print solver statistics
    print(f"{'Solver':<10} {'Instances':<12} {'Avg Makespan':<15} {'Avg Time':<12} {'Avg Gap %':<12}")
    print(f"{'-'*80}")
    
    for solver in sorted(by_solver.keys()):
        runs = by_solver[solver]
        avg_makespan = sum(r['makespan'] for r in runs) / len(runs)
        avg_time = sum(r['time'] for r in runs) / len(runs)
        avg_gap = sum(r['gap_percent'] for r in runs if r.get('gap_percent')) / len(runs)
        
        print(f"{solver.upper():<10} {len(runs):<12} {avg_makespan:<15.1f} "
              f"{avg_time:<12.4f} {avg_gap:<12.1f}")
    
    print(f"\n{'-'*80}")
    
    # Best solver by quality
    best_quality = min(by_solver.keys(), 
                      key=lambda s: sum(r['makespan'] for r in by_solver[s]) / len(by_solver[s]))
    print(f"Best Quality:  {best_quality.upper()}")
    
    # Fastest solver
    fastest = min(by_solver.keys(),
                 key=lambda s: sum(r['time'] for r in by_solver[s]) / len(by_solver[s]))
    print(f"Fastest:       {fastest.upper()}")
    
    print(f"\nTotal valid runs: {len(valid_results)}/{len(results)}")
    print(f"{'='*80}\n")


def main():
    parser = argparse.ArgumentParser(
        description='Batch testing for job shop scheduling solvers',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python scripts/run_batch.py --instances abz5 abz6 --solvers greedy csp
  python scripts/run_batch.py --preset small --solvers all
  python scripts/run_batch.py --preset abz -s all -o results/abz_results.csv
        """
    )
    
    parser.add_argument('-i', '--instances', nargs='+',
                       help='List of instance names')
    parser.add_argument('--preset', type=str,
                       choices=list(PRESETS.keys()) + ['all'],
                       help='Use preset instance list')
    parser.add_argument('-s', '--solvers', nargs='+',
                       help='List of solvers (greedy, dp, ga, csp, or all)')
    parser.add_argument('-o', '--output', type=str,
                       help='Output file path (.csv or .json)')
    parser.add_argument('--time-limit', type=int, default=60,
                       help='Time limit for CSP (default: 60s)')
    parser.add_argument('--ga-population', type=int, default=100,
                       help='GA population size (default: 100)')
    parser.add_argument('--ga-generations', type=int, default=200,
                       help='GA generations (default: 200)')
    
    args = parser.parse_args()
    
    # Determine instances
    if args.preset:
        if args.preset == 'all':
            instances = load_all_instances('./data')
            instance_list = sorted(instances.keys())
        else:
            instance_list = PRESETS[args.preset]
    elif args.instances:
        instance_list = args.instances
    else:
        parser.print_help()
        print("\nError: Specify --instances or --preset")
        sys.exit(1)
    
    # Determine solvers
    if args.solvers and 'all' in args.solvers:
        solver_list = ['greedy', 'dp', 'ga', 'csp']
    elif args.solvers:
        solver_list = args.solvers
    else:
        solver_list = ['greedy', 'dp', 'csp']  # Default: skip GA (slower)
    
    # Set output file
    if not args.output:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        args.output = f"results/batch_{timestamp}.csv"
    
    # Run batch test
    results = run_batch_test(
        instance_list,
        solver_list,
        time_limit=args.time_limit,
        ga_pop=args.ga_population,
        ga_gen=args.ga_generations,
        output_file=args.output
    )
    
    print(f"\n✓ Batch test completed!")
    print(f"  Total runs: {len(results)}")
    print(f"  Results saved: {args.output}")


if __name__ == "__main__":
    main()