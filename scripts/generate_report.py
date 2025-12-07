"""
Generate comprehensive benchmark report for all instances.

This script:
1. Runs all solvers on selected instances
2. Generates detailed CSV/Excel reports
3. Creates comparison visualizations
4. Produces summary statistics

Usage:
    python scripts/generate_report.py --preset small
    python scripts/generate_report.py --preset abz
    python scripts/generate_report.py --all  # WARNING: Takes a long time!
    python scripts/generate_report.py --instances abz5 abz6 ft06
"""

import sys
import os
import argparse
import csv
import json
from datetime import datetime
import pandas as pd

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
    'tiny': ['ft06'],
    'small': ['ft06', 'ft10', 'abz5', 'abz6'],
    'medium': ['abz5', 'abz6', 'abz7', 'la01', 'la02', 'la03', 'la04', 'la05'],
    'abz': ['abz5', 'abz6', 'abz7', 'abz8', 'abz9'],
    'ft': ['ft06', 'ft10', 'ft20'],
    'la_small': [f'la{i:02d}' for i in range(1, 11)],  # la01-la10
}


def run_comprehensive_benchmark(instances, include_ga=False, 
                                csp_time_limit=60, ga_params=None,
                                output_dir='results'):
    """
    Run comprehensive benchmark on multiple instances.
    
    Args:
        instances: List of instance names
        include_ga: Whether to include GA (slower)
        csp_time_limit: Time limit for CSP
        ga_params: Dict with GA parameters (pop_size, generations)
        output_dir: Where to save results
    
    Returns:
        DataFrame with all results
    """
    if ga_params is None:
        ga_params = {'population_size': 100, 'generations': 200}
    
    # Determine which solvers to run
    solvers_to_run = ['greedy', 'dp', 'csp']
    if include_ga:
        solvers_to_run.append('ga')
    
    print(f"\n{'='*80}")
    print(f"COMPREHENSIVE BENCHMARK REPORT")
    print(f"{'='*80}")
    print(f"Instances: {len(instances)}")
    print(f"Solvers: {', '.join(s.upper() for s in solvers_to_run)}")
    print(f"Total runs: {len(instances) * len(solvers_to_run)}")
    print(f"Estimated time: {len(instances) * len(solvers_to_run) * 0.5:.1f}s "
          f"(avg 0.5s/run, may vary)")
    print(f"{'='*80}\n")
    
    # Load all instances
    all_instances = load_all_instances('./data')
    
    results_list = []
    current = 0
    total = len(instances) * len(solvers_to_run)
    
    start_time = datetime.now()
    
    for inst_name in instances:
        if inst_name not in all_instances:
            print(f"⚠️  Skipping {inst_name}: not found")
            continue
        
        instance = all_instances[inst_name]
        lb = compute_lower_bound(instance)
        
        print(f"\n{'-'*80}")
        print(f"Instance: {inst_name} ({instance.num_jobs}×{instance.num_machines}, LB={lb})")
        print(f"{'-'*80}")
        
        for solver_name in solvers_to_run:
            current += 1
            progress = f"[{current}/{total}]"
            print(f"  {progress} {solver_name.upper():<8}", end=' ')
            
            try:
                # Create solver
                if solver_name == 'greedy':
                    solver = GreedySolver(instance)
                elif solver_name == 'dp':
                    solver = DPSolver(instance)
                elif solver_name == 'ga':
                    solver = GASolver(instance, **ga_params)
                elif solver_name == 'csp':
                    solver = CSPSolver(instance, time_limit=csp_time_limit)
                else:
                    print(f"Unknown solver")
                    continue
                
                # Solve
                result = solver.run()
                
                # Record results
                row = {
                    'instance': inst_name,
                    'num_jobs': instance.num_jobs,
                    'num_machines': instance.num_machines,
                    'total_operations': sum(len(instance.jobs[j]) for j in range(instance.num_jobs)),
                    'solver': solver_name,
                    'makespan': result['makespan'],
                    'time_seconds': result['time'],
                    'valid': result['valid'],
                    'status': result['status'],
                    'lower_bound': lb,
                    'gap_percent': 100 * (result['makespan'] - lb) / lb if result['makespan'] else None,
                    'optimality': 'OPTIMAL' if result.get('status') == 'OPTIMAL' else 'FEASIBLE'
                }
                
                if result.get('statistics'):
                    row['utilization_percent'] = result['statistics']['utilization']
                    row['total_work'] = result['statistics']['total_work']
                
                results_list.append(row)
                
                # Print summary
                valid_mark = '✓' if result['valid'] else '✗'
                gap = row['gap_percent']
                print(f"{valid_mark} MS={result['makespan']:<6} "
                      f"Time={result['time']:<8.4f}s Gap={gap:<6.1f}%")
                
            except Exception as e:
                print(f"✗ ERROR: {str(e)}")
                results_list.append({
                    'instance': inst_name,
                    'solver': solver_name,
                    'error': str(e),
                })
    
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    # Create DataFrame
    df = pd.DataFrame(results_list)
    
    print(f"\n{'='*80}")
    print(f"BENCHMARK COMPLETED")
    print(f"{'='*80}")
    print(f"Total time: {duration:.1f}s")
    print(f"Results: {len(results_list)} runs")
    print(f"Valid: {df['valid'].sum()}/{len(df)}")
    print(f"{'='*80}\n")
    
    return df


def generate_summary_report(df, output_dir='results'):
    """
    Generate summary report with statistics and analysis.
    
    Args:
        df: DataFrame with results
        output_dir: Where to save reports
    """
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Filter valid results
    valid_df = df[df['valid'] == True].copy()
    
    # Create summary report
    summary_file = os.path.join(output_dir, f'report_summary_{timestamp}.txt')
    
    with open(summary_file, 'w') as f:
        f.write("="*80 + "\n")
        f.write("JOB SHOP SCHEDULING - COMPREHENSIVE BENCHMARK REPORT\n")
        f.write("="*80 + "\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total runs: {len(df)}\n")
        f.write(f"Valid solutions: {len(valid_df)}/{len(df)}\n")
        f.write(f"Instances tested: {df['instance'].nunique()}\n")
        f.write(f"Solvers tested: {', '.join(df['solver'].unique())}\n")
        f.write("\n" + "="*80 + "\n")
        f.write("OVERALL SOLVER PERFORMANCE\n")
        f.write("="*80 + "\n\n")
        
        # Solver statistics
        if len(valid_df) > 0:
            solver_stats = valid_df.groupby('solver').agg({
                'makespan': ['mean', 'std', 'min', 'max'],
                'time_seconds': ['mean', 'std', 'min', 'max'],
                'gap_percent': ['mean', 'std', 'min', 'max'],
                'instance': 'count'
            }).round(2)
            
            f.write(solver_stats.to_string())
            f.write("\n\n" + "-"*80 + "\n\n")
            
            # Best performers
            f.write("BEST PERFORMERS\n")
            f.write("-"*80 + "\n")
            
            best_quality = valid_df.groupby('solver')['makespan'].mean().idxmin()
            f.write(f"Best Average Quality: {best_quality.upper()}\n")
            f.write(f"  Avg Makespan: {valid_df[valid_df['solver']==best_quality]['makespan'].mean():.1f}\n")
            f.write(f"  Avg Gap: {valid_df[valid_df['solver']==best_quality]['gap_percent'].mean():.1f}%\n\n")
            
            fastest = valid_df.groupby('solver')['time_seconds'].mean().idxmin()
            f.write(f"Fastest: {fastest.upper()}\n")
            f.write(f"  Avg Time: {valid_df[valid_df['solver']==fastest]['time_seconds'].mean():.4f}s\n\n")
            
            f.write("\n" + "-"*80 + "\n\n")
            
            # Instance difficulty
            f.write("INSTANCE DIFFICULTY (by average makespan)\n")
            f.write("-"*80 + "\n")
            
            inst_difficulty = valid_df.groupby('instance').agg({
                'makespan': 'mean',
                'gap_percent': 'mean',
                'num_jobs': 'first',
                'num_machines': 'first'
            }).sort_values('makespan', ascending=False)
            
            f.write(inst_difficulty.to_string())
    
    print(f"✓ Summary report: {summary_file}")
    return summary_file


def export_results(df, output_dir='results'):
    """
    Export results to multiple formats.
    
    Args:
        df: DataFrame with results
        output_dir: Where to save files
    """
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # CSV export
    csv_file = os.path.join(output_dir, f'benchmark_results_{timestamp}.csv')
    df.to_csv(csv_file, index=False)
    print(f"✓ CSV export: {csv_file}")
    
    # JSON export
    json_file = os.path.join(output_dir, f'benchmark_results_{timestamp}.json')
    df.to_json(json_file, orient='records', indent=2)
    print(f"✓ JSON export: {json_file}")
    
    # Excel export (if openpyxl available)
    try:
        excel_file = os.path.join(output_dir, f'benchmark_report_{timestamp}.xlsx')
        
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            # Main results
            df.to_excel(writer, sheet_name='All Results', index=False)
            
            # Valid results only
            valid_df = df[df['valid'] == True]
            if len(valid_df) > 0:
                valid_df.to_excel(writer, sheet_name='Valid Results', index=False)
                
                # Solver summary
                solver_summary = valid_df.groupby('solver').agg({
                    'makespan': ['mean', 'std', 'min', 'max'],
                    'time_seconds': ['mean', 'std', 'min', 'max'],
                    'gap_percent': ['mean', 'std', 'min', 'max'],
                    'instance': 'count'
                }).round(3)
                solver_summary.to_excel(writer, sheet_name='Solver Summary')
                
                # Instance summary
                instance_summary = valid_df.groupby('instance').agg({
                    'makespan': ['mean', 'std', 'min', 'max'],
                    'gap_percent': ['mean', 'std'],
                    'num_jobs': 'first',
                    'num_machines': 'first'
                }).round(2)
                instance_summary.to_excel(writer, sheet_name='Instance Summary')
                
                # Best solutions per instance
                best_per_instance = valid_df.loc[valid_df.groupby('instance')['makespan'].idxmin()]
                best_per_instance = best_per_instance[['instance', 'solver', 'makespan', 'time_seconds', 'gap_percent']]
                best_per_instance.to_excel(writer, sheet_name='Best Solutions', index=False)
        
        print(f"✓ Excel export: {excel_file}")
        
    except ImportError:
        print(f"⚠️  openpyxl not installed - skipping Excel export")
        print(f"   Install with: pip install openpyxl")
    
    return csv_file, json_file


def print_results_table(df):
    """Print formatted results table to console."""
    valid_df = df[df['valid'] == True]
    
    if len(valid_df) == 0:
        print("No valid results to display")
        return
    
    print(f"\n{'='*90}")
    print(f"DETAILED RESULTS TABLE")
    print(f"{'='*90}\n")
    
    # Group by instance
    for instance in sorted(valid_df['instance'].unique()):
        inst_df = valid_df[valid_df['instance'] == instance]
        
        print(f"\nInstance: {instance} ({inst_df.iloc[0]['num_jobs']}×{inst_df.iloc[0]['num_machines']})")
        print(f"  Lower Bound: {inst_df.iloc[0]['lower_bound']}")
        print(f"\n  {'Solver':<10} {'Makespan':<10} {'Time (s)':<12} {'Gap %':<10} {'Status':<10}")
        print(f"  {'-'*65}")
        
        for _, row in inst_df.iterrows():
            print(f"  {row['solver'].upper():<10} {row['makespan']:<10} "
                  f"{row['time_seconds']:<12.4f} {row['gap_percent']:<10.1f} "
                  f"{row['status']:<10}")
        
        # Best for this instance
        best = inst_df.loc[inst_df['makespan'].idxmin()]
        print(f"\n  → Best: {best['solver'].upper()} with makespan {best['makespan']}")
    
    print(f"\n{'='*90}\n")


def main():
    parser = argparse.ArgumentParser(
        description='Generate comprehensive benchmark report',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Quick report on small instances
  python scripts/generate_report.py --preset small
  
  # Full abz benchmark
  python scripts/generate_report.py --preset abz --include-ga
  
  # Custom instances
  python scripts/generate_report.py --instances abz5 abz6 ft06 ft10
  
  # All instances (WARNING: takes ~1-2 hours)
  python scripts/generate_report.py --all --skip-ga
        """
    )
    
    parser.add_argument('--preset', type=str,
                       choices=list(PRESETS.keys()),
                       help='Use preset instance list')
    parser.add_argument('--instances', nargs='+',
                       help='Specific instance names')
    parser.add_argument('--all', action='store_true',
                       help='Run on ALL 83 instances (takes long time!)')
    parser.add_argument('--include-ga', action='store_true',
                       help='Include GA solver (slower)')
    parser.add_argument('--skip-ga', action='store_true',
                       help='Skip GA solver (faster)')
    parser.add_argument('--csp-time-limit', type=int, default=60,
                       help='CSP time limit in seconds (default: 60)')
    parser.add_argument('--ga-population', type=int, default=100,
                       help='GA population size (default: 100)')
    parser.add_argument('--ga-generations', type=int, default=200,
                       help='GA generations (default: 200)')
    parser.add_argument('-o', '--output-dir', type=str, default='results',
                       help='Output directory (default: results/)')
    
    args = parser.parse_args()
    
    # Determine instance list
    if args.all:
        all_inst = load_all_instances('./data')
        instance_list = sorted(all_inst.keys())
        print(f"\n⚠️  WARNING: Running on ALL {len(instance_list)} instances!")
        print(f"   This may take 1-2 hours depending on settings.")
        response = input("   Continue? (yes/no): ")
        if response.lower() not in ['yes', 'y']:
            print("Cancelled.")
            return
    elif args.preset:
        instance_list = PRESETS[args.preset]
    elif args.instances:
        instance_list = args.instances
    else:
        parser.print_help()
        print("\nError: Specify --preset, --instances, or --all")
        sys.exit(1)
    
    # Determine if GA should run
    include_ga = args.include_ga and not args.skip_ga
    
    if args.skip_ga:
        include_ga = False
    
    # GA parameters
    ga_params = {
        'population_size': args.ga_population,
        'generations': args.ga_generations
    }
    
    # Run benchmark
    print(f"\nStarting benchmark...")
    df = run_comprehensive_benchmark(
        instance_list,
        include_ga=include_ga,
        csp_time_limit=args.csp_time_limit,
        ga_params=ga_params,
        output_dir=args.output_dir
    )
    
    # Export results
    print(f"\n{'='*80}")
    print(f"EXPORTING RESULTS")
    print(f"{'='*80}\n")
    
    csv_file, json_file = export_results(df, args.output_dir)
    summary_file = generate_summary_report(df, args.output_dir)
    
    # Print results table
    print_results_table(df)
    
    # Final summary
    print(f"\n{'='*80}")
    print(f"REPORT GENERATION COMPLETE")
    print(f"{'='*80}\n")
    print(f"Files generated:")
    print(f"  1. {csv_file}")
    print(f"  2. {json_file}")
    print(f"  3. {summary_file}")
    
    if len(df[df['valid'] == True]) > 0:
        excel_files = [f for f in os.listdir(args.output_dir) if f.startswith('benchmark_report_') and f.endswith('.xlsx')]
        if excel_files:
            print(f"  4. {os.path.join(args.output_dir, excel_files[-1])}")
    
    print(f"\n✓ All reports saved to: {args.output_dir}/")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    main()