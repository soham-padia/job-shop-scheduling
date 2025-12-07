"""
CSP Solver for Job Shop Scheduling using OR-Tools CP-SAT.

Guarantees:
1. Job precedence: Operations within each job execute in order
2. Machine capacity: No two operations on same machine overlap
3. All operations scheduled
"""

import sys
import os
from typing import Dict, List

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ortools.sat.python import cp_model
from data_loader import JobShopData
from utils import compute_horizon
from solvers.base_solver import BaseSolver


class CSPSolver(BaseSolver):
    """
    Constraint Satisfaction Programming solver using OR-Tools CP-SAT.
    
    Decision Variables:
        - S[(j,k)]: Start time of operation k in job j
        - E[(j,k)]: End time of operation k in job j
        - I[(j,k)]: Interval variable for operation (j,k)
        - Cmax: Makespan (completion time)
    
    Constraints:
        1. Job precedence: S[(j,k+1)] >= E[(j,k)] for all jobs j, operations k
        2. Machine capacity: NoOverlap for all operations on same machine
        3. Makespan: Cmax >= E[(j,k)] for all operations
    
    Objective:
        Minimize Cmax
    """
    
    def __init__(self, instance: JobShopData, time_limit: int = 300):
        """
        Initialize CSP solver.
        
        Args:
            instance: JobShopData instance
            time_limit: Time limit in seconds (default 300 = 5 minutes)
        """
        super().__init__(instance)
        self.time_limit = time_limit
        self.model = None
        self.solver = None
        self.status = None
    
    def solve(self) -> Dict:
        """
        Solve using CP-SAT constraint programming.
        
        Returns:
            Dictionary with solution details
        """
        print(f"\n{'='*70}")
        print(f"CSP Solver - {self.instance.instance_name}")
        print(f"{'='*70}")
        print(f"Jobs: {self.instance.num_jobs}, Machines: {self.instance.num_machines}")
        print(f"Time limit: {self.time_limit}s")
        print(f"{'='*70}\n")
        
        # Compute horizon (upper bound on makespan)
        horizon = compute_horizon(self.instance)
        print(f"Horizon (upper bound): {horizon}")
        
        # Build model
        print("Building CP-SAT model...")
        self.model = cp_model.CpModel()
        
        # ====================================================================
        # DECISION VARIABLES
        # ====================================================================
        S = {}  # Start times: S[(j, k)]
        E = {}  # End times: E[(j, k)]
        intervals = {}  # Interval variables: intervals[(j, k)]
        
        # Group intervals by machine for NoOverlap constraint
        machine_intervals = {m: [] for m in range(self.instance.num_machines)}
        
        print("Creating decision variables...")
        for job_id in range(self.instance.num_jobs):
            for op_id, (machine, duration) in enumerate(self.instance.jobs[job_id]):
                # Start time variable: S[(j,k)] ∈ [0, horizon]
                start = self.model.NewIntVar(0, horizon, f"S_{job_id}_{op_id}")
                
                # End time variable: E[(j,k)] ∈ [0, horizon]
                end = self.model.NewIntVar(0, horizon, f"E_{job_id}_{op_id}")
                
                # Interval variable: enforces end = start + duration
                interval = self.model.NewIntervalVar(
                    start, duration, end, f"I_{job_id}_{op_id}"
                )
                
                # Store variables
                S[(job_id, op_id)] = start
                E[(job_id, op_id)] = end
                intervals[(job_id, op_id)] = interval
                
                # Track intervals by machine
                machine_intervals[machine].append(interval)
        
        # ====================================================================
        # CONSTRAINT 1: JOB PRECEDENCE
        # ====================================================================
        print("Adding job precedence constraints...")
        precedence_count = 0
        for job_id in range(self.instance.num_jobs):
            num_ops = len(self.instance.jobs[job_id])
            for op_id in range(num_ops - 1):
                # Operation k+1 cannot start until operation k finishes
                # S[(j, k+1)] >= E[(j, k)]
                self.model.Add(S[(job_id, op_id + 1)] >= E[(job_id, op_id)])
                precedence_count += 1
        print(f"  Added {precedence_count} precedence constraints")
        
        # ====================================================================
        # CONSTRAINT 2: MACHINE CAPACITY (NO OVERLAP)
        # ====================================================================
        print("Adding machine no-overlap constraints...")
        overlap_count = 0
        for machine_id in range(self.instance.num_machines):
            if machine_intervals[machine_id]:
                # No two operations on same machine can overlap
                self.model.AddNoOverlap(machine_intervals[machine_id])
                overlap_count += len(machine_intervals[machine_id])
        print(f"  Added no-overlap for {overlap_count} operations across {self.instance.num_machines} machines")
        
        # ====================================================================
        # MAKESPAN VARIABLE
        # ====================================================================
        print("Defining makespan...")
        Cmax = self.model.NewIntVar(0, horizon, "Cmax")
        
        # Makespan must be >= all operation end times
        for job_id in range(self.instance.num_jobs):
            num_ops = len(self.instance.jobs[job_id])
            for op_id in range(num_ops):
                self.model.Add(Cmax >= E[(job_id, op_id)])
        
        # ====================================================================
        # OBJECTIVE: MINIMIZE MAKESPAN
        # ====================================================================
        self.model.Minimize(Cmax)
        print("Objective: Minimize makespan")
        
        # ====================================================================
        # SOLVE
        # ====================================================================
        print(f"\nSolving (time limit: {self.time_limit}s)...")
        self.solver = cp_model.CpSolver()
        self.solver.parameters.max_time_in_seconds = self.time_limit
        self.solver.parameters.num_search_workers = 8  # Parallel search
        
        import time
        solve_start = time.time()
        self.status = self.solver.Solve(self.model)
        solve_time = time.time() - solve_start
        
        # ====================================================================
        # EXTRACT SOLUTION
        # ====================================================================
        if self.status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            status_name = "OPTIMAL" if self.status == cp_model.OPTIMAL else "FEASIBLE"
            makespan = self.solver.Value(Cmax)
            
            print(f"\n{'='*70}")
            print(f"✓ Solution found: {status_name}")
            print(f"{'='*70}")
            print(f"Makespan: {makespan}")
            print(f"Solve time: {solve_time:.2f}s")
            print(f"{'='*70}\n")
            
            # Build schedule
            schedule = []
            for job_id in range(self.instance.num_jobs):
                for op_id, (machine, duration) in enumerate(self.instance.jobs[job_id]):
                    start_val = self.solver.Value(S[(job_id, op_id)])
                    end_val = self.solver.Value(E[(job_id, op_id)])
                    
                    schedule.append({
                        'job': job_id,
                        'op': op_id,
                        'machine': machine,
                        'start': start_val,
                        'end': end_val,
                        'duration': duration
                    })
            
            # Sort by start time for readability
            schedule.sort(key=lambda x: (x['machine'], x['start']))
            
            return {
                'schedule': schedule,
                'makespan': makespan,
                'time': solve_time,
                'status': status_name
            }
        else:
            print(f"\n{'='*70}")
            print(f"✗ No solution found")
            print(f"{'='*70}")
            print(f"Status: {self.solver.StatusName(self.status)}")
            print(f"Solve time: {solve_time:.2f}s")
            print(f"{'='*70}\n")
            
            return {
                'schedule': [],
                'makespan': None,
                'time': solve_time,
                'status': self.solver.StatusName(self.status)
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
    # Test CSP solver
    from data_loader import get_instance
    
    print("Testing CSP Solver...")
    
    # Load abz5 instance
    data_path = '../data' if os.path.exists('../data') else './data'
    instance = get_instance('abz5', data_path)  # abz5 is a 10x10 instance
    
    print(f"\nLoaded instance: {instance}")
    
    # Solve
    solver = CSPSolver(instance, time_limit=60)
    result = solver.run()
    
    # Print results
    solver.print_summary()
    
    if result['valid']:
        print("✓ Solution is VALID (all constraints satisfied)")
        solver.print_solution_details()
    else:
        print(f"✗ Solution is INVALID: {result['validation_message']}")