"""
Common utility functions for job shop scheduling.
"""

from typing import List, Dict, Tuple

# Use relative import when in package, absolute when run as script
try:
    from .data_loader import JobShopData
except ImportError:
    from data_loader import JobShopData


def compute_horizon(instance: JobShopData) -> int:
    """
    Compute upper bound on makespan (sum of all processing times).
    This is a loose bound but ensures search space is finite.
    
    Args:
        instance: JobShopData instance
    
    Returns:
        Horizon (maximum possible makespan)
    """
    total_time = 0
    for job_id in range(instance.num_jobs):
        for machine, duration in instance.jobs[job_id]:
            total_time += duration
    return total_time


def compute_critical_path_lower_bound(instance: JobShopData) -> int:
    """
    Compute critical path lower bound (longest job sequence).
    This is a proven lower bound ignoring machine constraints.
    
    Args:
        instance: JobShopData instance
    
    Returns:
        Lower bound on makespan
    """
    max_job_duration = 0
    for job_id in range(instance.num_jobs):
        job_duration = sum(duration for _, duration in instance.jobs[job_id])
        max_job_duration = max(max_job_duration, job_duration)
    return max_job_duration


def compute_machine_load_lower_bound(instance: JobShopData) -> int:
    """
    Compute machine load lower bound (maximum work on any machine).
    
    Args:
        instance: JobShopData instance
    
    Returns:
        Lower bound based on machine workload
    """
    machine_load = [0] * instance.num_machines
    
    for job_id in range(instance.num_jobs):
        for machine, duration in instance.jobs[job_id]:
            machine_load[machine] += duration
    
    return max(machine_load)


def compute_lower_bound(instance: JobShopData) -> int:
    """
    Compute tight lower bound (max of critical path and machine load).
    
    Args:
        instance: JobShopData instance
    
    Returns:
        Best known lower bound on makespan
    """
    cp_lb = compute_critical_path_lower_bound(instance)
    ml_lb = compute_machine_load_lower_bound(instance)
    return max(cp_lb, ml_lb)


def validate_schedule(schedule: List[Dict], instance: JobShopData) -> Tuple[bool, str]:
    """
    Validate if a schedule satisfies all constraints.
    
    Checks:
    1. Job precedence: operations within job are sequential
    2. Machine capacity: no overlaps on same machine
    3. All operations scheduled
    
    Args:
        schedule: List of operations with 'job', 'op', 'machine', 'start', 'end'
        instance: JobShopData instance
    
    Returns:
        (is_valid, error_message)
    """
    if not schedule:
        return False, "Empty schedule"
    
    # Check 1: All operations scheduled
    expected_ops = sum(len(instance.jobs[j]) for j in range(instance.num_jobs))
    if len(schedule) != expected_ops:
        return False, f"Expected {expected_ops} operations, got {len(schedule)}"
    
    # Check 2: Job precedence
    job_operations = {j: [] for j in range(instance.num_jobs)}
    for op in schedule:
        job_operations[op['job']].append(op)
    
    for job_id in range(instance.num_jobs):
        ops = sorted(job_operations[job_id], key=lambda x: x['op'])
        for i in range(len(ops) - 1):
            if ops[i]['end'] > ops[i + 1]['start']:
                return False, f"Job {job_id}: op {i} ends after op {i+1} starts"
    
    # Check 3: Machine non-overlap
    machine_operations = {m: [] for m in range(instance.num_machines)}
    for op in schedule:
        machine_operations[op['machine']].append(op)
    
    for machine_id in range(instance.num_machines):
        ops = sorted(machine_operations[machine_id], key=lambda x: x['start'])
        for i in range(len(ops) - 1):
            if ops[i]['end'] > ops[i + 1]['start']:
                return False, f"Machine {machine_id}: operations overlap"
    
    return True, "Valid schedule"


def compute_makespan(schedule: List[Dict]) -> int:
    """
    Compute makespan (maximum completion time).
    
    Args:
        schedule: List of operations with 'end' field
    
    Returns:
        Makespan
    """
    if not schedule:
        return 0
    return max(op['end'] for op in schedule)


def compute_statistics(schedule: List[Dict], instance: JobShopData) -> Dict:
    """
    Compute schedule statistics.
    
    Args:
        schedule: Completed schedule
        instance: JobShopData instance
    
    Returns:
        Dictionary with statistics
    """
    makespan = compute_makespan(schedule)
    total_work = sum(
        duration for job_id in range(instance.num_jobs)
        for _, duration in instance.jobs[job_id]
    )
    
    # Machine utilization
    machine_work = [0] * instance.num_machines
    for op in schedule:
        duration = op['end'] - op['start']
        machine_work[op['machine']] += duration
    
    utilization = 100 * total_work / (makespan * instance.num_machines) if makespan > 0 else 0
    
    return {
        'makespan': makespan,
        'total_work': total_work,
        'utilization': utilization,
        'machine_loads': machine_work,
        'max_machine_load': max(machine_work),
        'min_machine_load': min(machine_work),
    }


if __name__ == "__main__":
    # Test utilities
    import os
    from data_loader import load_all_instances
    
    print("Testing utilities...")
    
    # Determine correct path
    data_path = './data' if os.path.exists('./data') else '../data'
    instances = load_all_instances(data_path)
    
    if instances:
        # Get first instance
        instance_name = list(instances.keys())[0]
        instance = instances[instance_name]
        
        print(f"\nInstance: {instance}")
        print(f"Horizon: {compute_horizon(instance)}")
        print(f"Critical path LB: {compute_critical_path_lower_bound(instance)}")
        print(f"Machine load LB: {compute_machine_load_lower_bound(instance)}")
        print(f"Best LB: {compute_lower_bound(instance)}")
    else:
        print("No instances found!")