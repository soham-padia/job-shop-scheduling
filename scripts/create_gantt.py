"""
Dedicated Gantt chart generator for Job Shop Scheduling.

Creates separate or combined Gantt charts:
- By Machine view (shows no overlaps)
- By Job view (shows precedence)
- Combined view (both charts)

Usage:
    python scripts/create_gantt.py -i abz5 -s csp --view both
    python scripts/create_gantt.py -i ft06 -s greedy --view machine
    python scripts/create_gantt.py -i abz5 -s dp --view job -o results/my_gantt.png
"""

import sys
import os
import argparse

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

import matplotlib.pyplot as plt
import numpy as np

from src.data_loader import get_instance
from src.solvers.greedy_solver import GreedySolver
from src.solvers.dp_solver import DPSolver
from src.solvers.ga_solver import GASolver
from src.solvers.csp_solver import CSPSolver


def create_gantt_by_machine(schedule, instance, ax=None, title="Schedule by Machine"):
    """
    Create Gantt chart showing schedule by machine.
    Shows that no two operations overlap on same machine.
    
    Args:
        schedule: List of operations
        instance: JobShopData instance
        ax: Matplotlib axis (if None, creates new figure)
        title: Chart title
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(14, 8))
    
    # Color map for jobs
    job_colors = plt.cm.tab20(np.linspace(0, 1, instance.num_jobs))
    
    makespan = max(op['end'] for op in schedule)
    
    # Plot each operation
    for op in schedule:
        machine = op['machine']
        start = op['start']
        duration = op['duration']
        job = op['job']
        op_id = op['op']
        
        # Draw bar
        ax.barh(machine, duration, left=start, height=0.8,
               color=job_colors[job], edgecolor='black', linewidth=1.5, alpha=0.85)
        
        # Add label (job number)
        if duration > makespan * 0.015:  # Only if wide enough
            ax.text(start + duration/2, machine, f"J{job}",
                   ha='center', va='center', fontsize=10, fontweight='bold',
                   color='white')
    
    # Formatting
    ax.set_xlabel('Time (units)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Machine', fontsize=12, fontweight='bold')
    ax.set_title(title, fontsize=13, fontweight='bold', pad=10)
    ax.set_yticks(range(instance.num_machines))
    ax.set_yticklabels([f'Machine {i}' for i in range(instance.num_machines)])
    ax.grid(axis='x', alpha=0.3, linestyle='--')
    ax.set_xlim(0, makespan * 1.02)
    
    # Add legend
    job_patches = [plt.Rectangle((0,0),1,1, fc=job_colors[j], ec='black', linewidth=1.5) 
                   for j in range(min(10, instance.num_jobs))]
    job_labels = [f'Job {j}' for j in range(min(10, instance.num_jobs))]
    ax.legend(job_patches, job_labels, loc='upper right', ncol=2, fontsize=9)
    
    return ax


def create_gantt_by_job(schedule, instance, ax=None, title="Schedule by Job"):
    """
    Create Gantt chart showing schedule by job.
    Shows that operations within each job execute sequentially.
    
    Args:
        schedule: List of operations
        instance: JobShopData instance
        ax: Matplotlib axis (if None, creates new figure)
        title: Chart title
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(14, 8))
    
    # Color map for machines
    machine_colors = plt.cm.tab20b(np.linspace(0, 1, instance.num_machines))
    
    makespan = max(op['end'] for op in schedule)
    
    # Plot each operation
    for op in schedule:
        job = op['job']
        start = op['start']
        duration = op['duration']
        machine = op['machine']
        op_id = op['op']
        
        # Draw bar
        ax.barh(job, duration, left=start, height=0.8,
               color=machine_colors[machine], edgecolor='black', linewidth=1.5, alpha=0.85)
        
        # Add label (machine number)
        if duration > makespan * 0.015:
            ax.text(start + duration/2, job, f"M{machine}",
                   ha='center', va='center', fontsize=10, fontweight='bold',
                   color='white')
    
    # Formatting
    ax.set_xlabel('Time (units)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Job', fontsize=12, fontweight='bold')
    ax.set_title(title, fontsize=13, fontweight='bold', pad=10)
    ax.set_yticks(range(instance.num_jobs))
    ax.set_yticklabels([f'Job {i}' for i in range(instance.num_jobs)])
    ax.grid(axis='x', alpha=0.3, linestyle='--')
    ax.set_xlim(0, makespan * 1.02)
    
    # Add legend
    machine_patches = [plt.Rectangle((0,0),1,1, fc=machine_colors[m], ec='black', linewidth=1.5) 
                      for m in range(min(10, instance.num_machines))]
    machine_labels = [f'Machine {m}' for m in range(min(10, instance.num_machines))]
    ax.legend(machine_patches, machine_labels, loc='upper right', ncol=2, fontsize=9)
    
    return ax


def create_gantt_combined(schedule, instance, title_prefix=""):
    """
    Create combined Gantt chart with both machine and job views.
    
    Args:
        schedule: List of operations
        instance: JobShopData instance
        title_prefix: Prefix for titles (e.g., "CSP Solution - abz5")
    
    Returns:
        Figure object
    """
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 10))
    
    makespan = max(op['end'] for op in schedule)
    
    # Top chart: By Machine
    title1 = f"{title_prefix} - By Machine (No Overlaps)" if title_prefix else "Schedule by Machine"
    create_gantt_by_machine(schedule, instance, ax=ax1, title=title1)
    
    # Bottom chart: By Job
    title2 = f"{title_prefix} - By Job (Sequential Operations)" if title_prefix else "Schedule by Job"
    create_gantt_by_job(schedule, instance, ax=ax2, title=title2)
    
    # Overall title
    if title_prefix:
        fig.suptitle(f'{title_prefix} (Makespan: {makespan})', 
                    fontsize=15, fontweight='bold', y=0.995)
    
    plt.tight_layout()
    
    return fig


def main():
    parser = argparse.ArgumentParser(
        description='Create Gantt charts for job shop scheduling',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Combined view (both machine and job charts)
  python scripts/create_gantt.py -i abz5 -s csp --view both
  
  # Machine view only
  python scripts/create_gantt.py -i abz5 -s csp --view machine
  
  # Job view only
  python scripts/create_gantt.py -i abz5 -s greedy --view job
  
  # Save to specific file
  python scripts/create_gantt.py -i ft06 -s csp --view both -o results/ft06_schedule.png
  
  # High resolution for presentation
  python scripts/create_gantt.py -i abz5 -s csp --view both --dpi 300
        """
    )
    
    parser.add_argument('-i', '--instance', type=str, required=True,
                       help='Instance name (e.g., abz5, ft06)')
    parser.add_argument('-s', '--solver', type=str, required=True,
                       choices=['greedy', 'dp', 'ga', 'csp'],
                       help='Solver to use')
    parser.add_argument('--view', type=str, default='both',
                       choices=['machine', 'job', 'both'],
                       help='Which view to create (default: both)')
    parser.add_argument('-o', '--output', type=str,
                       help='Output file path (default: auto-generated)')
    parser.add_argument('--dpi', type=int, default=150,
                       help='Resolution in DPI (default: 150, use 300 for presentation)')
    parser.add_argument('--no-show', action='store_true',
                       help='Save only, do not display')
    parser.add_argument('--time-limit', type=int, default=60,
                       help='CSP time limit (default: 60s)')
    
    args = parser.parse_args()
    
    # Load instance
    print(f"\nLoading instance {args.instance}...")
    instance = get_instance(args.instance, './data')
    print(f"Instance: {instance}")
    
    # Create solver
    print(f"Running {args.solver.upper()} solver...")
    if args.solver == 'greedy':
        solver = GreedySolver(instance)
    elif args.solver == 'dp':
        solver = DPSolver(instance)
    elif args.solver == 'ga':
        solver = GASolver(instance, population_size=100, generations=200)
    elif args.solver == 'csp':
        solver = CSPSolver(instance, time_limit=args.time_limit)
    
    # Solve
    result = solver.run()
    
    if not result['valid']:
        print(f"\n⚠️  WARNING: Solution is INVALID: {result['validation_message']}")
        print("Gantt chart will show constraint violations (if any)")
    
    schedule = result['schedule']
    makespan = result['makespan']
    
    print(f"\n✓ Solution found:")
    print(f"  Makespan: {makespan}")
    print(f"  Valid: {result['valid']}")
    print(f"  Time: {result['time']:.4f}s")
    
    # Create output filename if not specified
    if not args.output:
        os.makedirs('results', exist_ok=True)
        args.output = f"results/gantt_{args.instance}_{args.solver}_{args.view}.png"
    
    # Create Gantt chart based on view
    print(f"\nCreating Gantt chart ({args.view} view)...")
    
    title_prefix = f"{args.solver.upper()} Solution - {args.instance}"
    
    if args.view == 'both':
        fig = create_gantt_combined(schedule, instance, title_prefix=title_prefix)
    
    elif args.view == 'machine':
        fig, ax = plt.subplots(figsize=(14, 6))
        create_gantt_by_machine(schedule, instance, ax=ax, 
                               title=f"{title_prefix} - By Machine (Makespan: {makespan})")
    
    elif args.view == 'job':
        fig, ax = plt.subplots(figsize=(14, 6))
        create_gantt_by_job(schedule, instance, ax=ax,
                           title=f"{title_prefix} - By Job (Makespan: {makespan})")
    
    # Save
    plt.savefig(args.output, dpi=args.dpi, bbox_inches='tight')
    print(f"✓ Saved Gantt chart to: {args.output}")
    
    # Show
    if not args.no_show:
        plt.show()
    else:
        plt.close()
    
    print(f"\n{'='*70}")
    print(f"Gantt Chart Summary:")
    print(f"{'='*70}")
    print(f"Instance:  {args.instance}")
    print(f"Solver:    {args.solver.upper()}")
    print(f"View:      {args.view}")
    print(f"Makespan:  {makespan}")
    print(f"Output:    {args.output}")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()