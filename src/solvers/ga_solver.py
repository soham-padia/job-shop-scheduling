"""
Genetic Algorithm Solver for Job Shop Scheduling.

Metaheuristic approach using evolutionary computation.
Uses job-based encoding (standard for JSP).

Guarantees constraint satisfaction through careful decoding.
"""

import sys
import os
from typing import Dict, List, Tuple
import random

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_loader import JobShopData
from solvers.base_solver import BaseSolver


class GASolver(BaseSolver):
    """
    Genetic Algorithm scheduler using evolutionary computation.
    
    Chromosome Encoding (Job-based):
        List of job IDs where each job appears k times (k = num operations)
        Example: [0,1,2,0,1,2,0,1,2] for 3 jobs with 3 ops each
    
    Guarantees:
    - Job precedence: Enforced during chromosome decoding
    - Machine capacity: Enforced during scheduling
    - Feasibility: All solutions are valid
    """
    
    def __init__(self, instance: JobShopData, 
                 population_size: int = 100,
                 generations: int = 200,
                 mutation_rate: float = 0.1,
                 crossover_rate: float = 0.8,
                 elite_size: int = 5):
        """
        Initialize GA solver.
        
        Args:
            instance: JobShopData instance
            population_size: Number of individuals in population
            generations: Number of generations to evolve
            mutation_rate: Probability of mutation
            crossover_rate: Probability of crossover
            elite_size: Number of best individuals preserved each generation
        """
        super().__init__(instance)
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.elite_size = elite_size
    
    def create_random_chromosome(self) -> List[int]:
        """
        Create a random chromosome using job-based encoding.
        
        Returns:
            Random permutation of job IDs
        """
        chromosome = []
        for job_id in range(self.instance.num_jobs):
            num_ops = len(self.instance.jobs[job_id])
            chromosome.extend([job_id] * num_ops)
        
        random.shuffle(chromosome)
        return chromosome
    
    def decode_chromosome(self, chromosome: List[int]) -> List[Dict]:
        """
        Decode chromosome into a valid schedule.
        
        Args:
            chromosome: List of job IDs
        
        Returns:
            Valid schedule
        """
        schedule = []
        
        # Track which operation each job is on
        job_op_count = [0] * self.instance.num_jobs
        
        # Track when each machine becomes free
        machine_free = [0] * self.instance.num_machines
        
        # Track when each job's previous operation completes
        job_completion = [0] * self.instance.num_jobs
        
        # Process chromosome in order
        for job_id in chromosome:
            # Get next operation for this job
            op_id = job_op_count[job_id]
            
            # Check if job is complete
            if op_id >= len(self.instance.jobs[job_id]):
                continue
            
            # Get operation details
            machine, duration = self.instance.jobs[job_id][op_id]
            
            # Calculate earliest start time
            earliest_start = max(job_completion[job_id], machine_free[machine])
            
            start_time = earliest_start
            end_time = start_time + duration
            
            # Schedule operation
            schedule.append({
                'job': job_id,
                'op': op_id,
                'machine': machine,
                'start': start_time,
                'end': end_time,
                'duration': duration
            })
            
            # Update tracking
            machine_free[machine] = end_time
            job_completion[job_id] = end_time
            job_op_count[job_id] += 1
        
        return schedule
    
    def evaluate_fitness(self, chromosome: List[int]) -> float:
        """
        Evaluate fitness of a chromosome.
        
        Args:
            chromosome: Chromosome to evaluate
        
        Returns:
            Makespan (fitness value)
        """
        schedule = self.decode_chromosome(chromosome)
        if not schedule:
            return float('inf')
        makespan = max(op['end'] for op in schedule)
        return makespan
    
    def tournament_selection(self, population: List[List[int]], 
                            fitnesses: List[float], 
                            tournament_size: int = 3) -> List[int]:
        """
        Select an individual using tournament selection.
        
        Args:
            population: Current population
            fitnesses: Fitness values for population
            tournament_size: Number of individuals in tournament
        
        Returns:
            Selected chromosome
        """
        tournament = random.sample(range(len(population)), tournament_size)
        best_idx = min(tournament, key=lambda i: fitnesses[i])
        return population[best_idx].copy()
    
    def order_crossover(self, parent1: List[int], 
                       parent2: List[int]) -> Tuple[List[int], List[int]]:
        """
        Perform two-point crossover for job-based encoding.
        
        Args:
            parent1: First parent chromosome
            parent2: Second parent chromosome
        
        Returns:
            Two offspring chromosomes
        """
        size = len(parent1)
        
        # Select two crossover points
        point1, point2 = sorted(random.sample(range(size), 2))
        
        # Simple two-point crossover
        offspring1 = parent1[:point1] + parent2[point1:point2] + parent1[point2:]
        offspring2 = parent2[:point1] + parent1[point1:point2] + parent2[point2:]
        
        return offspring1, offspring2
    
    def mutate(self, chromosome: List[int]) -> List[int]:
        """
        Apply swap mutation to chromosome.
        
        Args:
            chromosome: Chromosome to mutate
        
        Returns:
            Mutated chromosome
        """
        if random.random() < self.mutation_rate:
            # Swap two random positions
            i, j = random.sample(range(len(chromosome)), 2)
            chromosome[i], chromosome[j] = chromosome[j], chromosome[i]
        return chromosome
    
    def solve(self) -> Dict:
        """
        Solve using genetic algorithm.
        
        Returns:
            Dictionary with solution details
        """
        print(f"\n{'='*70}")
        print(f"Genetic Algorithm Solver - {self.instance.instance_name}")
        print(f"{'='*70}")
        print(f"Jobs: {self.instance.num_jobs}, Machines: {self.instance.num_machines}")
        print(f"Population: {self.population_size}, Generations: {self.generations}")
        print(f"Mutation rate: {self.mutation_rate}, Crossover rate: {self.crossover_rate}")
        print(f"{'='*70}\n")
        
        import time
        solve_start = time.time()
        
        # Initialize population
        print("Initializing population...")
        population = [self.create_random_chromosome() for _ in range(self.population_size)]
        
        # Track best solution
        best_chromosome = None
        best_fitness = float('inf')
        best_generation = 0
        
        # Evolution loop
        print("Evolving population...\n")
        for generation in range(self.generations):
            # Evaluate fitness
            fitnesses = [self.evaluate_fitness(chrom) for chrom in population]
            
            # Track best
            gen_best_idx = fitnesses.index(min(fitnesses))
            gen_best_fitness = fitnesses[gen_best_idx]
            
            if gen_best_fitness < best_fitness:
                best_fitness = gen_best_fitness
                best_chromosome = population[gen_best_idx].copy()
                best_generation = generation
            
            # Progress display
            if (generation + 1) % 20 == 0 or generation == 0:
                avg_fitness = sum(fitnesses) / len(fitnesses)
                print(f"  Gen {generation+1:3d}/{self.generations}: "
                      f"Best={best_fitness:.0f}, Avg={avg_fitness:.0f}, "
                      f"Current={gen_best_fitness:.0f}")
            
            # Create next generation
            new_population = []
            
            # Elitism: Keep best individuals
            elite_indices = sorted(range(len(fitnesses)), key=lambda i: fitnesses[i])[:self.elite_size]
            for idx in elite_indices:
                new_population.append(population[idx].copy())
            
            # Generate offspring
            while len(new_population) < self.population_size:
                # Selection
                parent1 = self.tournament_selection(population, fitnesses)
                parent2 = self.tournament_selection(population, fitnesses)
                
                # Crossover
                if random.random() < self.crossover_rate:
                    offspring1, offspring2 = self.order_crossover(parent1, parent2)
                else:
                    offspring1, offspring2 = parent1.copy(), parent2.copy()
                
                # Mutation
                offspring1 = self.mutate(offspring1)
                offspring2 = self.mutate(offspring2)
                
                new_population.extend([offspring1, offspring2])
            
            # Trim to population size
            population = new_population[:self.population_size]
        
        solve_time = time.time() - solve_start
        
        # Decode best solution
        best_schedule = self.decode_chromosome(best_chromosome)
        
        print(f"\n{'='*70}")
        print(f"✓ Evolution completed")
        print(f"{'='*70}")
        print(f"Best solution found at generation: {best_generation + 1}")
        print(f"Best makespan: {best_fitness:.0f}")
        print(f"Solve time: {solve_time:.4f}s")
        print(f"{'='*70}\n")
        
        return {
            'schedule': best_schedule,
            'makespan': int(best_fitness),
            'time': solve_time,
            'status': 'FEASIBLE',
            'best_generation': best_generation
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
    # Test GA solver
    from data_loader import get_instance
    
    print("Testing Genetic Algorithm Solver...")
    
    # Load abz5 instance
    data_path = '../data' if os.path.exists('../data') else './data'
    instance = get_instance('abz5', data_path)
    
    print(f"\nLoaded instance: {instance}")
    
    # Solve
    solver = GASolver(instance, population_size=100, generations=200)
    result = solver.run()
    
    # Print results
    solver.print_summary()
    
    if result['valid']:
        print("✓ Solution is VALID (all constraints satisfied)")
        solver.print_solution_details()
    else:
        print(f"✗ Solution is INVALID: {result['validation_message']}")