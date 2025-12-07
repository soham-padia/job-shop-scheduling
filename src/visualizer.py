"""
Visualization tools for Job Shop Scheduling.

Creates Gantt charts and comparison plots.

Functions:
- create_gantt_by_machine(): Chart showing operations on each machine
- create_gantt_by_job(): Chart showing operations for each job
- create_gantt_chart(): Combined chart (both machine and job views)
- create_solver_comparison_chart(): Compare multiple solvers
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from typing import List, Dict
import os

try:
    from .data_loader import JobShopData
except ImportError:
    from data_loader import JobShopData


def create_gantt_by_machine(schedule: List[Dict], instance: JobShopData,
                            ax=None, title="Schedule by Machine"):
    """
    Create Gantt chart by machine view.
    Shows no overlaps - each machine processes one job at a time.
    
    Args:
        schedule: List of operations
        instance: JobShopData instance
        ax: Matplotlib axis (creates new if None)
        title: Chart title
    
    Returns:
        Matplotlib axis
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(14, 6))
    
    job_colors = plt.cm.tab20(np.linspace(0, 1, instance.num_jobs))
    makespan = max(op['end'] for op in schedule)
    
    for op in schedule:
        machine = op['machine']
        start = op['start']
        duration = op['duration']
        job = op['job']
        
        ax.barh(machine, duration, left=start, height=0.8,
               color=job_colors[job], edgecolor='black', linewidth=1.5, alpha=0.85)
        
        if duration > makespan * 0.015:
            ax.text(start + duration/2, machine, f"J{job}",
                   ha='center', va='center', fontsize=10, fontweight='bold', color='white')
    
    ax.set_xlabel('Time (units)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Machine', fontsize=12, fontweight='bold')
    ax.set_title(title, fontsize=13, fontweight='bold')
    ax.set_yticks(range(instance.num_machines))
    ax.set_yticklabels([f'M{i}' for i in range(instance.num_machines)])
    ax.grid(axis='x', alpha=0.3, linestyle='--')
    ax.set_xlim(0, makespan * 1.02)
    
    return ax


def create_gantt_by_job(schedule: List[Dict], instance: JobShopData,
                       ax=None, title="Schedule by Job"):
    """
    Create Gantt chart by job view.
    Shows precedence - operations within each job are sequential.
    
    Args:
        schedule: List of operations
        instance: JobShopData instance
        ax: Matplotlib axis (creates new if None)
        title: Chart title
    
    Returns:
        Matplotlib axis
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(14, 6))
    
    machine_colors = plt.cm.tab20b(np.linspace(0, 1, instance.num_machines))
    makespan = max(op['end'] for op in schedule)
    
    for op in schedule:
        job = op['job']
        start = op['start']
        duration = op['duration']
        machine = op['machine']
        
        ax.barh(job, duration, left=start, height=0.8,
               color=machine_colors[machine], edgecolor='black', linewidth=1.5, alpha=0.85)
        
        if duration > makespan * 0.015:
            ax.text(start + duration/2, job, f"M{machine}",
                   ha='center', va='center', fontsize=10, fontweight='bold', color='white')
    
    ax.set_xlabel('Time (units)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Job', fontsize=12, fontweight='bold')
    ax.set_title(title, fontsize=13, fontweight='bold')
    ax.set_yticks(range(instance.num_jobs))
    ax.set_yticklabels([f'J{i}' for i in range(instance.num_jobs)])
    ax.grid(axis='x', alpha=0.3, linestyle='--')
    ax.set_xlim(0, makespan * 1.02)
    
    return ax


def create_gantt_chart(schedule: List[Dict], instance: JobShopData, 
                       title: str = "Job Shop Schedule",
                       output_file: str = None,
                       show_plot: bool = True):
    """
    Create Gantt chart visualization of schedule.
    
    Args:
        schedule: List of scheduled operations
        instance: JobShopData instance
        title: Chart title
        output_file: Path to save figure (optional)
        show_plot: Whether to display the plot
    """
    if not schedule:
        print("Empty schedule - cannot create Gantt chart")
        return
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, 10))
    
    # Color maps
    job_colors = plt.cm.tab20(np.linspace(0, 1, instance.num_jobs))
    machine_colors = plt.cm.tab20b(np.linspace(0, 1, instance.num_machines))
    
    makespan = max(op['end'] for op in schedule)
    
    # ========================================================================
    # CHART 1: By Machine (shows no overlaps)
    # ========================================================================
    ax = ax1
    
    for op in schedule:
        machine = op['machine']
        start = op['start']
        duration = op['duration']
        job = op['job']
        
        # Draw bar
        ax.barh(machine, duration, left=start, height=0.8,
               color=job_colors[job], edgecolor='black', linewidth=1)
        
        # Add label
        if duration > makespan * 0.02:  # Only label if wide enough
            ax.text(start + duration/2, machine, f"J{job}",
                   ha='center', va='center', fontsize=9, fontweight='bold',
                   color='white')
    
    ax.set_xlabel('Time', fontsize=11, fontweight='bold')
    ax.set_ylabel('Machine', fontsize=11, fontweight='bold')
    ax.set_title(f'{title} - By Machine (No Overlaps)', fontsize=12, fontweight='bold')
    ax.set_yticks(range(instance.num_machines))
    ax.set_yticklabels([f'M{i}' for i in range(instance.num_machines)])
    ax.grid(axis='x', alpha=0.3)
    ax.set_xlim(0, makespan * 1.02)
    
    # ========================================================================
    # CHART 2: By Job (shows precedence)
    # ========================================================================
    ax = ax2
    
    for op in schedule:
        job = op['job']
        start = op['start']
        duration = op['duration']
        machine = op['machine']
        
        # Draw bar
        ax.barh(job, duration, left=start, height=0.8,
               color=machine_colors[machine], edgecolor='black', linewidth=1)
        
        # Add label
        if duration > makespan * 0.02:
            ax.text(start + duration/2, job, f"M{machine}",
                   ha='center', va='center', fontsize=9, fontweight='bold',
                   color='white')
    
    ax.set_xlabel('Time', fontsize=11, fontweight='bold')
    ax.set_ylabel('Job', fontsize=11, fontweight='bold')
    ax.set_title(f'{title} - By Job (Sequential Operations)', fontsize=12, fontweight='bold')
    ax.set_yticks(range(instance.num_jobs))
    ax.set_yticklabels([f'J{i}' for i in range(instance.num_jobs)])
    ax.grid(axis='x', alpha=0.3)
    ax.set_xlim(0, makespan * 1.02)
    
    plt.tight_layout()
    
    # Save if requested
    if output_file:
        os.makedirs(os.path.dirname(output_file) if os.path.dirname(output_file) else '.', 
                   exist_ok=True)
        plt.savefig(output_file, dpi=150, bbox_inches='tight')
        print(f"✓ Saved Gantt chart to: {output_file}")
    
    # Show if requested
    if show_plot:
        plt.show()
    else:
        plt.close()


def create_solver_comparison_chart(results: Dict[str, Dict], instance_name: str,
                                   output_file: str = None, show_plot: bool = True):
    """
    Create comparison chart for multiple solvers.
    
    Args:
        results: Dictionary mapping solver_name -> result_dict
        instance_name: Name of instance
        output_file: Path to save figure
        show_plot: Whether to display the plot
    """
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle(f'Solver Comparison: {instance_name}', fontsize=16, fontweight='bold')
    
    solvers = list(results.keys())
    solver_labels = [s.upper() for s in solvers]
    
    # ========================================================================
    # CHART 1: Makespan Comparison
    # ========================================================================
    ax = axes[0, 0]
    makespans = [results[s]['makespan'] for s in solvers]
    colors = ['#ff9999', '#ffcc99', '#99ff99', '#66b3ff'][:len(solvers)]
    
    bars = ax.bar(solver_labels, makespans, color=colors, edgecolor='black', linewidth=2)
    
    for bar, ms in zip(bars, makespans):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, height + max(makespans)*0.02,
               f'{ms}', ha='center', va='bottom', fontsize=11, fontweight='bold')
    
    ax.set_ylabel('Makespan (time units)', fontsize=11, fontweight='bold')
    ax.set_title('Solution Quality', fontsize=12, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)
    
    # ========================================================================
    # CHART 2: Solve Time Comparison
    # ========================================================================
    ax = axes[0, 1]
    times = [results[s]['time'] for s in solvers]
    
    bars = ax.bar(solver_labels, times, color=colors, edgecolor='black', linewidth=2)
    
    for bar, t in zip(bars, times):
        height = bar.get_height()
        label = f'{t*1000:.1f}ms' if t < 1 else f'{t:.2f}s'
        ax.text(bar.get_x() + bar.get_width()/2, height * 1.1,
               label, ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    ax.set_ylabel('Time (seconds)', fontsize=11, fontweight='bold')
    ax.set_title('Execution Time', fontsize=12, fontweight='bold')
    ax.set_yscale('log')
    ax.grid(axis='y', alpha=0.3, which='both')
    
    # ========================================================================
    # CHART 3: Quality vs Speed Trade-off
    # ========================================================================
    ax = axes[1, 0]
    
    for i, s in enumerate(solvers):
        ax.scatter(times[i], makespans[i], s=400, color=colors[i],
                  edgecolor='black', linewidth=2, label=solver_labels[i], zorder=3)
        ax.text(times[i], makespans[i] - max(makespans)*0.03, solver_labels[i],
               ha='center', va='top', fontsize=10, fontweight='bold')
    
    ax.set_xlabel('Time (seconds, log scale)', fontsize=11, fontweight='bold')
    ax.set_ylabel('Makespan (time units)', fontsize=11, fontweight='bold')
    ax.set_title('Quality vs Speed Trade-off', fontsize=12, fontweight='bold')
    ax.set_xscale('log')
    ax.grid(alpha=0.3)
    ax.legend(loc='best')
    
    # ========================================================================
    # CHART 4: Utilization Comparison
    # ========================================================================
    ax = axes[1, 1]
    
    if all(results[s].get('statistics') for s in solvers):
        utils = [results[s]['statistics']['utilization'] for s in solvers]
        bars = ax.bar(solver_labels, utils, color=colors, edgecolor='black', linewidth=2)
        
        for bar, u in zip(bars, utils):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, height + 2,
                   f'{u:.1f}%', ha='center', va='bottom', fontsize=11, fontweight='bold')
        
        ax.set_ylabel('Utilization (%)', fontsize=11, fontweight='bold')
        ax.set_title('Machine Utilization', fontsize=12, fontweight='bold')
        ax.set_ylim(0, 100)
        ax.grid(axis='y', alpha=0.3)
    else:
        ax.text(0.5, 0.5, 'Utilization data\nnot available', 
               ha='center', va='center', transform=ax.transAxes, fontsize=12)
        ax.axis('off')
    
    plt.tight_layout()
    
    # Save if requested
    if output_file:
        os.makedirs(os.path.dirname(output_file) if os.path.dirname(output_file) else '.', 
                   exist_ok=True)
        plt.savefig(output_file, dpi=150, bbox_inches='tight')
        print(f"✓ Saved comparison chart to: {output_file}")
    
    # Show if requested
    if show_plot:
        plt.show()
    else:
        plt.close()


if __name__ == "__main__":
    # Test visualization
    from data_loader import get_instance
    from solvers.greedy_solver import GreedySolver
    
    print("Testing visualizer...")
    
    # Load instance and solve
    data_path = '../data' if os.path.exists('../data') else './data'
    instance = get_instance('ft06', data_path)
    
    solver = GreedySolver(instance)
    result = solver.run()
    
    # Create Gantt chart
    if result['valid']:
        create_gantt_chart(result['schedule'], instance, 
                          title=f"Greedy Solution - {instance.instance_name}",
                          output_file='results/test_gantt.png',
                          show_plot=False)
        print("✓ Test Gantt chart created")