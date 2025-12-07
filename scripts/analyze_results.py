"""
Analyze and export job shop scheduling results.

Usage:
    python scripts/analyze_results.py --input results/batch_results.csv
    python scripts/analyze_results.py --generate --instances abz5 ft06 --solvers all
"""

import sys
import os
import argparse
import csv
import json
import pandas as pd
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.data_loader import get_instance, load_all_instances
from src.solvers.greedy_solver import GreedySolver
from src.solvers.dp_solver import DPSolver
from src.solvers.ga_solver import GASolver
from src.solvers.csp_solver import CSPSolver
from src.utils import compute_lower_bound


def generate_results(instances, solvers, output_file='results/analysis.csv'):
    """
    Generate fresh results by running solvers.
    
    Args:
        instances: List of instance names
        solvers: List of solver names
        output_file: Where to save results
    
    Returns:
        DataFrame with results
    """
    all_instances = load_all_instances('./data')
    
    print(f"\n{'='*70}")
    print(f"GENERATING RESULTS")
    print(f"{'='*70}")
    print(f"Instances: {len(instances)}")
    print(f"Solvers: {len(solvers)}")
    print(f"Total runs: {len(instances) * len(solvers)}")
    print(f"{'='*70}\n")
    
    results_list = []
    current = 0
    total = len(instances) * len(solvers)
    
    for inst_name in instances:
        if inst_name not in all_instances:
            print(f"⚠️  Skipping {inst_name}: not found")
            continue
        
        instance = all_instances[inst_name]
        lb = compute_lower_bound(instance)
        
        for solver_name in solvers:
            current += 1
            print(f"[{current}/{total}] {inst_name} + {solver_name.upper()}...", end=' ')
            
            try:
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
                    print(f"Unknown solver")
                    continue
                
                # Solve
                result = solver.run()
                
                # Record results
                row = {
                    'instance': inst_name,
                    'num_jobs': instance.num_jobs,
                    'num_machines': instance.num_machines,
                    'solver': solver_name,
                    'makespan': result['makespan'],
                    'time_seconds': result['time'],
                    'valid': result['valid'],
                    'status': result['status'],
                    'lower_bound': lb,
                    'gap_percent': 100 * (result['makespan'] - lb) / lb if result['makespan'] else None
                }
                
                if result.get('statistics'):
                    row['utilization'] = result['statistics']['utilization']
                    row['total_work'] = result['statistics']['total_work']
                
                results_list.append(row)
                
                valid_mark = '✓' if result['valid'] else '✗'
                print(f"{valid_mark} {result['makespan']}")
                
            except Exception as e:
                print(f"✗ ERROR: {e}")
    
    # Create DataFrame
    df = pd.DataFrame(results_list)
    
    # Save to CSV
    os.makedirs(os.path.dirname(output_file) if os.path.dirname(output_file) else '.', 
               exist_ok=True)
    df.to_csv(output_file, index=False)
    print(f"\n✓ Results saved to: {output_file}")
    
    return df


def analyze_results_file(input_file):
    """
    Analyze results from a CSV or JSON file.
    
    Args:
        input_file: Path to results file
    """
    print(f"\n{'='*70}")
    print(f"ANALYZING RESULTS FROM: {input_file}")
    print(f"{'='*70}\n")
    
    # Load data
    if input_file.endswith('.csv'):
        df = pd.read_csv(input_file)
    elif input_file.endswith('.json'):
        with open(input_file, 'r') as f:
            data = json.load(f)
        df = pd.DataFrame(data)
    else:
        print(f"Error: Unsupported file format. Use .csv or .json")
        return
    
    print(f"Loaded {len(df)} results\n")
    
    # Overall statistics
    print(f"{'='*70}")
    print(f"OVERALL STATISTICS")
    print(f"{'='*70}\n")
    
    print(f"Total runs: {len(df)}")
    print(f"Instances tested: {df['instance'].nunique()}")
    print(f"Solvers tested: {', '.join(df['solver'].unique())}")
    print(f"Valid solutions: {df['valid'].sum()}/{len(df)}")
    
    # Group by solver
    print(f"\n{'='*70}")
    print(f"SOLVER PERFORMANCE")
    print(f"{'='*70}\n")
    
    solver_stats = df.groupby('solver').agg({
        'makespan': ['mean', 'std', 'min', 'max'],
        'time_seconds': ['mean', 'std'],
        'gap_percent': ['mean', 'std'],
        'valid': 'sum'
    }).round(2)
    
    print(solver_stats)
    
    # Best solver by quality
    print(f"\n{'='*70}")
    print(f"BEST SOLVERS")
    print(f"{'='*70}\n")
    
    valid_df = df[df['valid'] == True]
    
    if len(valid_df) > 0:
        best_quality = valid_df.groupby('solver')['makespan'].mean().idxmin()
        fastest = valid_df.groupby('solver')['time_seconds'].mean().idxmin()
        
        print(f"Best Average Quality: {best_quality.upper()}")
        print(f"  Avg makespan: {valid_df[valid_df['solver'] == best_quality]['makespan'].mean():.1f}")
        
        print(f"\nFastest: {fastest.upper()}")
        print(f"  Avg time: {valid_df[valid_df['solver'] == fastest]['time_seconds'].mean():.4f}s")
    
    # Instance difficulty ranking
    print(f"\n{'='*70}")
    print(f"INSTANCE DIFFICULTY (by average makespan)")
    print(f"{'='*70}\n")
    
    instance_difficulty = valid_df.groupby('instance').agg({
        'makespan': 'mean',
        'gap_percent': 'mean'
    }).sort_values('makespan', ascending=False).head(10)
    
    print(instance_difficulty)
    
    # Export summary
    summary_file = input_file.replace('.csv', '_summary.txt').replace('.json', '_summary.txt')
    with open(summary_file, 'w') as f:
        f.write(f"Analysis of {input_file}\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"Total runs: {len(df)}\n")
        f.write(f"Valid solutions: {df['valid'].sum()}/{len(df)}\n\n")
        f.write(f"Solver Statistics:\n")
        f.write(solver_stats.to_string())
    
    print(f"\n✓ Summary saved to: {summary_file}")


def export_to_excel(df, output_file):
    """
    Export results to Excel with formatting.
    
    Args:
        df: DataFrame with results
        output_file: Excel file path
    """
    try:
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            # Main results
            df.to_excel(writer, sheet_name='Results', index=False)
            
            # Summary by solver
            solver_summary = df.groupby('solver').agg({
                'makespan': ['mean', 'std', 'min', 'max'],
                'time_seconds': ['mean', 'std'],
                'valid': 'sum'
            }).round(2)
            solver_summary.to_excel(writer, sheet_name='Solver Summary')
            
            # Summary by instance
            instance_summary = df.groupby('instance').agg({
                'makespan': ['mean', 'std'],
                'gap_percent': ['mean', 'std']
            }).round(2)
            instance_summary.to_excel(writer, sheet_name='Instance Summary')
        
        print(f"✓ Excel file saved to: {output_file}")
    
    except ImportError:
        print("⚠️  openpyxl not installed. Install with: pip install openpyxl")
        print("   Falling back to CSV export")
        csv_file = output_file.replace('.xlsx', '.csv')
        df.to_csv(csv_file, index=False)
        print(f"✓ CSV saved to: {csv_file}")


def main():
    parser = argparse.ArgumentParser(
        description='Analyze job shop scheduling results',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze existing results
  python scripts/analyze_results.py --input results/batch_results.csv
  
  # Generate and analyze new results
  python scripts/analyze_results.py --generate --instances abz5 ft06 --solvers greedy csp
  
  # Export to Excel
  python scripts/analyze_results.py --input results/batch.csv --excel results/report.xlsx
        """
    )
    
    parser.add_argument('--input', type=str,
                       help='Input CSV/JSON file to analyze')
    parser.add_argument('--generate', action='store_true',
                       help='Generate fresh results')
    parser.add_argument('--instances', nargs='+',
                       help='Instances to test (with --generate)')
    parser.add_argument('--solvers', nargs='+',
                       help='Solvers to test (with --generate)')
    parser.add_argument('--output', type=str,
                       help='Output file for generated results')
    parser.add_argument('--excel', type=str,
                       help='Export to Excel file')
    
    args = parser.parse_args()
    
    # Generate new results
    if args.generate:
        if not args.instances or not args.solvers:
            print("Error: --generate requires --instances and --solvers")
            sys.exit(1)
        
        output = args.output or 'results/generated_results.csv'
        
        # Handle 'all' keyword
        if 'all' in args.solvers:
            solver_list = ['greedy', 'dp', 'ga', 'csp']
        else:
            solver_list = args.solvers
        
        df = generate_results(args.instances, solver_list, output)
        
        # Analyze generated results
        if args.excel:
            export_to_excel(df, args.excel)
    
    # Analyze existing file
    elif args.input:
        analyze_results_file(args.input)
        
        # Export to Excel if requested
        if args.excel:
            df = pd.read_csv(args.input) if args.input.endswith('.csv') else pd.read_json(args.input)
            export_to_excel(df, args.excel)
    
    else:
        parser.print_help()
        print("\nError: Specify --input or --generate")
        sys.exit(1)


if __name__ == "__main__":
    main()