"""
Dynamic Programming Solver for Job Shop Scheduling.

Uses DP concepts:
1. Subproblem decomposition: Each operation scheduling is a subproblem
2. Optimal substructure: Local optimal choices lead to good global solution
3. State tracking: DP table tracks earliest completion times
4. Priority-based decisions: Uses critical path and machine load heuristics

Guarantees constraint satisfaction but not global optimality.
"""

import sys
import os
from typing import Dict, List, Tuple
import heapq

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_loader import JobShopData
from solvers.base_solver import BaseSolver


class DPSolver(BaseSolver):
    """
    Dynamic Programming scheduler with intelligent priority rules.
    
    Strategy:
    1. Compute job priorities based on total processing time (critical path)
    2. Use DP table to track earliest possible completion for each operation
    3. Schedule operations considering:
       - Job precedence (DP constraint)
       - Machine availability (resource constraint)
       - Operation priority (longest remaining work first)
    
    DP Table:
        dp[job_id][op_id] = earliest completion time for operation (job_id, op_id)
    
    Guarantees:
    - Job precedence: Op k+1 starts after op k finishes
    - Machine capacity: No overlaps
    - Feasibility: Valid solution always found
    """
    
    def __init__(self, instance: JobShopData):
        """
        Initialize DP solver.
        
        Args:
            instance: JobShopData instance
        """
        super().__init__(instance)
        self.job_priorities = None
    
    def compute_job_priorities(self) -> Dict[int, float]:
        """
        Compute priority for each job based on total processing time.
        Longer jobs get higher priority (critical path heuristic).
        
        Returns:
            Dictionary mapping job_id -> priority (higher = more important)
        """
        priorities = {}
        for job_id in range(self.instance.num_jobs):
            total_time = sum(duration for _, duration in self.instance.jobs[job_id])
            priorities[job_id] = total_time
        return priorities
    
    def compute_remaining_work(self, job_id: int, op_index: int) -> int:
        """
        Compute remaining work for a job from given operation onwards.
        
        Args:
            job_id: Job identifier
            op_index: Current operation index
        
        Returns:
            Total remaining processing time
        """
        remaining = 0
        for i in range(op_index, len(self.instance.jobs[job_id])):
            remaining += self.instance.jobs[job_id][i][1]  # duration
        return remaining
    
    def solve(self) -> Dict:
        """
        Solve using dynamic programming with priority scheduling.
        
        Returns:
            Dictionary with solution details
        """
        print(f"\n{'='*70}")
        print(f"Dynamic Programming Solver - {self.instance.instance_name}")
        print(f"{'='*70}")
        print(f"Jobs: {self.instance.num_jobs}, Machines: {self.instance.num_machines}")
        print(f"Strategy: DP-based priority scheduling (longest remaining work first)")
        print(f"{'='*70}\n")
        
        import time
        solve_start = time.time()
        
        # Compute job priorities
        self.job_priorities = self.compute_job_priorities()
        print("Computing job priorities (critical path heuristic)...")
        print(f"  Job priorities: {[self.job_priorities[j] for j in range(min(5, self.instance.num_jobs))]}")
        
        # Initialize data structures
        schedule = []
        
        # DP table: dp[job_id][op_id] = earliest completion time
        dp = {}
        for job_id in range(self.instance.num_jobs):
            dp[job_id] = {}
        
        # Track when each machine becomes free
        machine_free = [0] * self.instance.num_machines
        
        # Track when each job's previous operation completes
        job_completion = [0] * self.instance.num_jobs
        
        # Track which operation each job is on
        job_op_index = [0] * self.instance.num_jobs
        
        # Priority queue: (priority, ready_time, job_id)
        # Lower priority value = schedule first
        # Priority = -remaining_work (negative so longest work has lowest value)
        pq = []
        for job_id in range(self.instance.num_jobs):
            remaining = self.compute_remaining_work(job_id, 0)
            # Priority: (negative remaining work, ready time, job_id)
            # This schedules jobs with more remaining work first
            heapq.heappush(pq, (-remaining, 0, job_id))
        
        operations_scheduled = 0
        total_operations = sum(len(self.instance.jobs[j]) for j in range(self.instance.num_jobs))
        
        print("Scheduling operations using DP...")
        
        while pq:
            neg_remaining, ready_time, job_id = heapq.heappop(pq)
            
            # Get current operation for this job
            op_index = job_op_index[job_id]
            
            # Check if job is complete
            if op_index >= len(self.instance.jobs[job_id]):
                continue
            
            # Get operation details
            machine, duration = self.instance.jobs[job_id][op_index]
            
            # DP: Calculate earliest start time
            # Cannot start before:
            # 1. Previous operation in same job finishes (DP constraint)
            # 2. Machine is free (resource constraint)
            earliest_start = max(job_completion[job_id], machine_free[machine])
            
            start_time = earliest_start
            end_time = start_time + duration
            
            # Update DP table
            dp[job_id][op_index] = end_time
            
            # Schedule this operation
            schedule.append({
                'job': job_id,
                'op': op_index,
                'machine': machine,
                'start': start_time,
                'end': end_time,
                'duration': duration
            })
            
            # Update tracking
            machine_free[machine] = end_time
            job_completion[job_id] = end_time
            job_op_index[job_id] += 1
            operations_scheduled += 1
            
            # Add next operation for this job to queue (if exists)
            if job_op_index[job_id] < len(self.instance.jobs[job_id]):
                # Calculate remaining work for priority
                remaining = self.compute_remaining_work(job_id, job_op_index[job_id])
                # Next operation can't start before this one finishes
                heapq.heappush(pq, (-remaining, end_time, job_id))
            
            # Progress indicator
            if operations_scheduled % 10 == 0 or operations_scheduled == total_operations:
                print(f"  Progress: {operations_scheduled}/{total_operations} operations scheduled", end='\r')
        
        print(f"\n  ✓ All {total_operations} operations scheduled using DP")
        
        solve_time = time.time() - solve_start
        makespan = max(op['end'] for op in schedule) if schedule else 0
        
        print(f"\n{'='*70}")
        print(f"✓ DP Solution completed")
        print(f"{'='*70}")
        print(f"Makespan: {makespan}")
        print(f"Solve time: {solve_time:.4f}s")
        print(f"{'='*70}\n")
        
        return {
            'schedule': schedule,
            'makespan': makespan,
            'time': solve_time,
            'status': 'FEASIBLE',
            'dp_table': dp  # Include DP table for analysis
        }
    
    def print_solution_details(self):
        """Print detailed solution information."""
        if not self.schedule:
            print("No solution available")
            return
        
        print(f"\n{'='*70}")
        print("SOLUTION DETAILS")
        print(f"{'='*70}\n")
        
        # By job
        print("Schedule by Job (respects precedence via DP):")
        print("-" * 70)
        by_job = self.get_schedule_by_job()
        for job_id in sorted(by_job.keys()):
            priority = self.job_priorities[job_id] if self.job_priorities else 0
            print(f"\nJob {job_id} (priority={priority:.0f}):")
            for op in by_job[job_id]:
                print(f"  Op {op['op']}: Machine {op['machine']}, "
                      f"[{op['start']:4d}, {op['end']:4d}), duration={op['duration']}")
        
        # By machine
        print(f"\n\nSchedule by Machine (no overlaps):")
        print("-" * 70)
        by_machine = self.get_schedule_by_machine()
        for machine_id in sorted(by_machine.keys()):
            print(f"\nMachine {machine_id}:")
            for op in by_machine[machine_id]:
                print(f"  Job {op['job']}, Op {op['op']}: "
                      f"[{op['start']:4d}, {op['end']:4d}), duration={op['duration']}")
        
        print(f"\n{'='*70}\n")


if __name__ == "__main__":
    # Test DP solver
    from data_loader import get_instance
    
    print("Testing Dynamic Programming Solver...")
    
    # Load abz5 instance
    data_path = '../data' if os.path.exists('../data') else './data'
    instance = get_instance('abz5', data_path)
    
    print(f"\nLoaded instance: {instance}")
    
    # Solve
    solver = DPSolver(instance)
    result = solver.run()
    
    # Print results
    solver.print_summary()
    
    if result['valid']:
        print("✓ Solution is VALID (all constraints satisfied)")
        solver.print_solution_details()
    else:
        print(f"✗ Solution is INVALID: {result['validation_message']}")