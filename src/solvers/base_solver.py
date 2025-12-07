"""
Abstract base class for all job shop scheduling solvers.
"""

from abc import ABC, abstractmethod
from typing import Dict, List
import time
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_loader import JobShopData
from utils import compute_makespan, compute_statistics, validate_schedule


class BaseSolver(ABC):
    """Abstract base class for job shop schedulers."""
    
    def __init__(self, instance: JobShopData):
        """
        Initialize solver with a job shop instance.
        
        Args:
            instance: JobShopData instance to solve
        """
        self.instance = instance
        self.schedule = None
        self.makespan = None
        self.solve_time = None
        self.statistics = None
    
    @abstractmethod
    def solve(self) -> Dict:
        """
        Solve the job shop scheduling problem.
        Must be implemented by subclasses.
        
        Returns:
            Dictionary with keys:
                - 'schedule': List of operations
                - 'makespan': Total completion time
                - 'time': Solving time in seconds
                - 'statistics': Additional metrics
        """
        pass
    
    def _solve_wrapper(self) -> Dict:
        """
        Internal wrapper that times the solve() method.
        
        Returns:
            Solution dictionary
        """
        start_time = time.time()
        result = self.solve()
        end_time = time.time()
        
        # Store results
        self.schedule = result.get('schedule', [])
        self.makespan = result.get('makespan', compute_makespan(self.schedule))
        self.solve_time = result.get('time', end_time - start_time)
        
        # Compute statistics
        if self.schedule:
            self.statistics = compute_statistics(self.schedule, self.instance)
        
        return {
            'schedule': self.schedule,
            'makespan': self.makespan,
            'time': self.solve_time,
            'statistics': self.statistics,
            'solver': self.__class__.__name__,
            'status': result.get('status', 'UNKNOWN')  # Preserve status from solver
        }
    
    def run(self) -> Dict:
        """
        Public method to solve the problem.
        Calls _solve_wrapper which times and validates.
        
        Returns:
            Solution dictionary
        """
        result = self._solve_wrapper()
        
        # Validate solution
        is_valid, msg = validate_schedule(self.schedule, self.instance)
        result['valid'] = is_valid
        result['validation_message'] = msg
        
        if not is_valid:
            print(f"WARNING: Solution is INVALID: {msg}")
        
        return result
    
    def print_summary(self):
        """Print a summary of the solution."""
        if self.makespan is None:
            print(f"{self.__class__.__name__}: No solution computed yet")
            return
        
        print(f"\n{'='*70}")
        print(f"{self.__class__.__name__} - Solution Summary")
        print(f"{'='*70}")
        print(f"Instance:     {self.instance.instance_name}")
        print(f"Jobs:         {self.instance.num_jobs}")
        print(f"Machines:     {self.instance.num_machines}")
        print(f"Makespan:     {self.makespan}")
        print(f"Solve Time:   {self.solve_time:.4f}s")
        
        if self.statistics:
            print(f"Utilization:  {self.statistics['utilization']:.1f}%")
            print(f"Total Work:   {self.statistics['total_work']}")
        
        print(f"{'='*70}\n")
    
    def get_schedule_by_machine(self) -> Dict[int, List[Dict]]:
        """
        Group schedule by machine.
        
        Returns:
            Dictionary mapping machine_id -> list of operations
        """
        if not self.schedule:
            return {}
        
        by_machine = {m: [] for m in range(self.instance.num_machines)}
        for op in self.schedule:
            by_machine[op['machine']].append(op)
        
        # Sort each machine's operations by start time
        for machine in by_machine:
            by_machine[machine].sort(key=lambda x: x['start'])
        
        return by_machine
    
    def get_schedule_by_job(self) -> Dict[int, List[Dict]]:
        """
        Group schedule by job.
        
        Returns:
            Dictionary mapping job_id -> list of operations
        """
        if not self.schedule:
            return {}
        
        by_job = {j: [] for j in range(self.instance.num_jobs)}
        for op in self.schedule:
            by_job[op['job']].append(op)
        
        # Sort each job's operations by operation id
        for job in by_job:
            by_job[job].sort(key=lambda x: x['op'])
        
        return by_job


if __name__ == "__main__":
    print("Base solver is an abstract class.")
    print("Use specific solver implementations:")
    print("  - GreedySolver")
    print("  - CSPSolver")
    print("  - DPSolver")
    print("  - GASolver")