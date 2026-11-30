import random

from environment.generator import generate_simulation_data
from problem.allocation_problem import AllocationProblem
from algorithms.baselines import BASELINES
from algorithms.genetic import genetic_algorithm
from algorithms.memetic import memetic_algorithm
from metrics.metrics import evaluate_allocation

def compare_algorithms(problem, seed=0):
    allocations = {}
    for name, baseline in BASELINES.items():
        allocations[name] = baseline(problem, random.Random(seed))
    allocations["GA"] = genetic_algorithm(problem, seed=seed)["best_chromosome"]
    allocations["MA"] = memetic_algorithm(problem, seed=seed)["best_chromosome"]

    return {name: evaluate_allocation(problem, a) for name, a in allocations.items()}

def print_table(results):
    print(f"{'Algorithm':<12}{'Feasible':>9}{'Cost':>10}{'Response':>10}{'Imbalance':>11}"
          f"{'Time util':>11}{'Mem util':>10}{'Fitness':>9}")
    for name, r in results.items():
        if "total_cost" not in r:
            print(f"{name:<12}  INVALID: {r['violations']}")
            continue
        print(f"{name:<12}{str(r['feasible']):>9}{r['total_cost']:>10.0f}{r['avg_response_time']:>10.2f}"
              f"{r['load_imbalance']:>11.3f}{r['time_utilization']:>11.2f}"
              f"{r['memory_utilization']:>10.2f}{r['fitness']:>9.3f}")
    print("\nLower is better: Cost, Response, Imbalance, Fitness.  Higher is better: Time util.")

if __name__ == "__main__":
    tasks, servers = generate_simulation_data(num_tasks=30, num_resources=5, seed=1)
    tasks = sorted(tasks, key=lambda t: (t.arrival_time, t.task_id))

    problem = AllocationProblem(tasks, servers)
    print_table(compare_algorithms(problem, seed=0))