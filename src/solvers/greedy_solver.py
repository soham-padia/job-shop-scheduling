"""
Greedy Solver for Job Shop Scheduling.

Fast heuristic that schedules operations based on priority rules.
Guarantees constraint satisfaction but not optimality.

Strategy:
- Always schedule the next available operation
- Respect job precedence (can't start op k+1 until op k finishes)
- Respect machine capacity (operations on same machine don't overlap)
"""

import sys
import os
from typing import Dict, List, Tuple
import heapq

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_loader import JobShopData
from solvers.base_solver import BaseSolver


class GreedySolver(BaseSolver):
    """
    Greedy scheduler using priority queue.
    
    Algorithm:
    1. Initialize: All jobs ready to start operation 0
    2. While operations remain:
       a. Pick next available operation (earliest ready time)
       b. Schedule on its required machine at earliest possible time
       c. Update machine availability and job progress
    3. Return complete schedule
    
    Guarantees:
    - Job precedence: Op k+1 starts after op k finishes
    - Machine capacity: No overlaps
    - Feasibility: Valid solution always found
    """
    
    def __init__(self, instance: JobShopData):
        """
        Initialize greedy solver.
        
        Args:
            instance: JobShopData instance
        """
        super().__init__(instance)
    
    def solve(self) -> Dict:
        """
        Solve using greedy scheduling.
        
        Returns:
            Dictionary with solution details
        """
        print(f"\n{'='*70}")
        print(f"Greedy Solver - {self.instance.instance_name}")
        print(f"{'='*70}")
        print(f"Jobs: {self.instance.num_jobs}, Machines: {self.instance.num_machines}")
        print(f"Strategy: Schedule operations in earliest-available order")
        print(f"{'='*70}\n")
        
        import time
        solve_start = time.time()
        
        # Initialize data structures
        schedule = []
        
        # Track when each machine becomes free
        machine_free = [0] * self.instance.num_machines
        
        # Track when each job's previous operation completes
        job_completion = [0] * self.instance.num_jobs
        
        # Track which operation each job is on
        job_op_index = [0] * self.instance.num_jobs
        
        # Priority queue: (ready_time, job_id)
        # ready_time = earliest time this job's next operation can start
        pq = [(0, job_id) for job_id in range(self.instance.num_jobs)]
        heapq.heapify(pq)
        
        operations_scheduled = 0
        total_operations = sum(len(self.instance.jobs[j]) for j in range(self.instance.num_jobs))
        
        print("Scheduling operations...")
        
        while pq:
            ready_time, job_id = heapq.heappop(pq)
            
            # Get current operation for this job
            op_index = job_op_index[job_id]
            
            # Check if job is complete
            if op_index >= len(self.instance.jobs[job_id]):
                continue
            
            # Get operation details
            machine, duration = self.instance.jobs[job_id][op_index]
            
            # Calculate start time:
            # - Cannot start before previous operation in same job finishes
            # - Cannot start before machine is free
            earliest_start = max(job_completion[job_id], machine_free[machine])
            
            start_time = earliest_start
            end_time = start_time + duration
            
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
                # Next operation can't start before this one finishes
                heapq.heappush(pq, (end_time, job_id))
            
            # Progress indicator
            if operations_scheduled % 10 == 0 or operations_scheduled == total_operations:
                print(f"  Progress: {operations_scheduled}/{total_operations} operations scheduled", end='\r')
        
        print(f"\n  ✓ All {total_operations} operations scheduled")
        
        solve_time = time.time() - solve_start
        makespan = max(op['end'] for op in schedule) if schedule else 0
        
        print(f"\n{'='*70}")
        print(f"✓ Solution completed")
        print(f"{'='*70}")
        print(f"Makespan: {makespan}")
        print(f"Solve time: {solve_time:.4f}s")
        print(f"{'='*70}\n")
        
        return {
            'schedule': schedule,
            'makespan': makespan,
            'time': solve_time,
            'status': 'FEASIBLE'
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
        print("Schedule by Job (respects precedence):")
        print("-" * 70)
        by_job = self.get_schedule_by_job()
        for job_id in sorted(by_job.keys()):
            print(f"\nJob {job_id}:")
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
    # Test greedy solver
    from data_loader import get_instance
    
    print("Testing Greedy Solver...")
    
    # Load abz5 instance
    data_path = '../data' if os.path.exists('../data') else './data'
    instance = get_instance('abz5', data_path)
    
    print(f"\nLoaded instance: {instance}")
    
    # Solve
    solver = GreedySolver(instance)
    result = solver.run()
    
    # Print results
    solver.print_summary()
    
    if result['valid']:
        print("✓ Solution is VALID (all constraints satisfied)")
        solver.print_solution_details()
    else:
        print(f"✗ Solution is INVALID: {result['validation_message']}")