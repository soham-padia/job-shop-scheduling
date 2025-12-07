"""
Data loader for job shop scheduling instances.
Parses jobshop1.txt and jobshop2.txt files.
"""

import os
from typing import Dict, List, Tuple


class JobShopData:
    """Container for a single job shop instance."""
    
    def __init__(self, instance_name: str, num_jobs: int, num_machines: int, 
                 jobs: Dict[int, List[Tuple[int, int]]]):
        """
        Args:
            instance_name: Unique identifier (e.g., "abz5")
            num_jobs: Number of jobs
            num_machines: Number of machines
            jobs: Dict mapping job_id -> [(machine, duration), ...]
        """
        self.instance_name = instance_name
        self.num_jobs = num_jobs
        self.num_machines = num_machines
        self.jobs = jobs
    
    def get_operation(self, job_id: int, op_id: int) -> Tuple[int, int]:
        """Get (machine, duration) for a specific operation."""
        return self.jobs[job_id][op_id]
    
    def __repr__(self):
        return (f"JobShopData(name={self.instance_name}, "
                f"jobs={self.num_jobs}, machines={self.num_machines})")


def parse_jobshop_file(filepath: str, debug: bool = False) -> Dict[str, JobShopData]:
    """
    Parse a jobshop data file.
    
    Format (OR-Library format):
        - Lines starting with "instance" mark instance names
        - Description lines (ignored)
        - Line with "num_jobs num_machines"
        - Followed by num_jobs lines with machine/time pairs
    
    Args:
        filepath: Path to jobshop data file
        debug: Print debug information
    
    Returns:
        Dictionary mapping instance_name -> JobShopData
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    if debug:
        print(f"\nParsing {filepath}")
        print(f"Total lines: {len(lines)}")
        print(f"\nFirst 50 lines preview:")
        for i in range(min(50, len(lines))):
            line = lines[i].strip()
            if line:
                print(f"  {i:3d}: {line[:80]}")
    
    instances = {}
    i = 0
    
    while i < len(lines):
        line = lines[i].strip()
        
        # Look for instance marker - must be a line that starts with "instance"
        # (after stripping whitespace), not just containing "instance"
        if line.lower().startswith('instance') and not line.startswith('+'):
            # Extract instance name
            # Line format: "instance abz5" or "instance  abz5"
            tokens = line.split()
            if len(tokens) >= 2:
                instance_name = tokens[1].rstrip('.,;:')  # Remove trailing punctuation
            else:
                instance_name = f"inst_{len(instances)+1}"
            
            if debug:
                print(f"\n--- Found instance: {instance_name} at line {i}")
                print(f"    Raw line: '{line}'")
            
            i += 1
            
            # Skip description and separator lines to find "num_jobs num_machines"
            num_jobs = None
            num_machines = None
            
            while i < len(lines):
                line = lines[i].strip()
                tokens = line.split()
                
                # Found the "num_jobs num_machines" line
                if len(tokens) == 2 and tokens[0].isdigit() and tokens[1].isdigit():
                    num_jobs = int(tokens[0])
                    num_machines = int(tokens[1])
                    if debug:
                        print(f"    Jobs: {num_jobs}, Machines: {num_machines} at line {i}")
                    i += 1
                    break
                i += 1
                
                if i >= len(lines):
                    if debug:
                        print(f"    WARNING: Reached end without finding job/machine counts")
                    break
            
            if num_jobs is None:
                if debug:
                    print(f"    Skipping - no job/machine counts found")
                continue
            
            # Parse job data
            job_data = []
            jobs_parsed = 0
            
            while i < len(lines) and jobs_parsed < num_jobs:
                line = lines[i].strip()
                
                # Skip empty lines and separators
                if not line or '+' in line:
                    i += 1
                    continue
                
                # Check if line looks like it's starting a new instance
                if 'instance' in line.lower():
                    break
                
                tokens = line.split()
                
                # Check if this is job data (all digits, even number of tokens)
                if tokens and all(t.isdigit() for t in tokens) and len(tokens) % 2 == 0:
                    operations = []
                    for j in range(0, len(tokens), 2):
                        machine = int(tokens[j])
                        time = int(tokens[j + 1])
                        operations.append((machine, time))
                    job_data.append(operations)
                    jobs_parsed += 1
                    
                    if debug and jobs_parsed <= 2:
                        print(f"    Job {jobs_parsed}: {len(operations)} operations")
                
                i += 1
            
            # Store instance if we got all jobs
            if len(job_data) == num_jobs:
                jobs_dict = {j: job_data[j] for j in range(len(job_data))}
                instances[instance_name] = JobShopData(
                    instance_name, num_jobs, num_machines, jobs_dict
                )
                if debug:
                    print(f"    ✓ Successfully parsed {instance_name}")
            else:
                if debug:
                    print(f"    ✗ Failed: Expected {num_jobs} jobs, got {len(job_data)}")
        else:
            i += 1
    
    return instances


def load_all_instances(data_dir: str = './data', verbose: bool = False, debug: bool = False) -> Dict[str, JobShopData]:
    """
    Load all jobshop instances from a directory.
    
    Args:
        data_dir: Directory containing jobshop files
        verbose: Print loading information
        debug: Print detailed debug information
    
    Returns:
        Dictionary mapping instance_name -> JobShopData
    """
    all_instances = {}
    
    for filename in ['jobshop1.txt', 'jobshop2.txt']:
        filepath = os.path.join(data_dir, filename)
        if os.path.exists(filepath):
            instances = parse_jobshop_file(filepath, debug=debug)
            all_instances.update(instances)
            if verbose:
                print(f"Loaded {len(instances)} instances from {filename}")
        elif verbose:
            print(f"File not found: {filepath}")
    
    return all_instances


def get_instance(instance_name: str, data_dir: str = './data') -> JobShopData:
    """
    Load a specific instance by name.
    
    Args:
        instance_name: Name of instance (e.g., "abz5", "ft06", "la01")
        data_dir: Directory containing jobshop files
    
    Returns:
        JobShopData object
    """
    all_instances = load_all_instances(data_dir)
    
    if instance_name not in all_instances:
        available = list(all_instances.keys())
        raise ValueError(
            f"Instance '{instance_name}' not found.\n"
            f"Available instances ({len(available)} total): {available[:10]}..."
        )
    
    return all_instances[instance_name]


if __name__ == "__main__":
    # Test the data loader
    import sys
    
    print("Testing data loader...")
    
    # Determine correct path based on where script is run from
    # If running from project root: python src/data_loader.py -> use './data'
    # If running from src/: python data_loader.py -> use '../data'
    data_path = './data' if os.path.exists('./data') else '../data'
    
    print(f"Using data directory: {data_path}")
    
    # Load all instances with debug mode
    instances = load_all_instances(data_path, verbose=True, debug=True)
    print(f"\n{'='*60}")
    print(f"Total instances loaded: {len(instances)}")
    print(f"{'='*60}")
    
    # Show ALL instance names
    if instances:
        all_names = sorted(instances.keys())
        print(f"\nAll instances ({len(all_names)}):")
        for i, name in enumerate(all_names, 1):
            print(f"  {i:2d}. {name}")
        
        # Check if abz5 exists
        if 'abz5' in instances:
            print(f"\n✓ abz5 found!")
            print(f"  {instances['abz5']}")
        else:
            print(f"\n✗ abz5 NOT FOUND!")
            print(f"  Looking for similar names...")
            for name in all_names:
                if 'abz' in name.lower() or '5' in name:
                    print(f"    - {name}")
    else:
        print("\n⚠️  No instances found! Check your data files.")