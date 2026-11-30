"""Experiment runner (Member 6).

Dynamic setting: tasks arrive over time and are handled in batches (split_into_batches
from main.py). Each batch is solved on its own, but it starts from the servers' busy times
and the memory already used by the previous batches.

    python -m experiments.run_experiments

Experiments
    workload    different numbers of tasks (5 servers)
    robustness  different numbers of servers (50 tasks)
    config      different GA / MA settings (40 tasks, 5 servers)
"""

import csv
import os
import random
import time

from algorithms.baselines import BASELINES
from algorithms.genetic import genetic_algorithm
from algorithms.memetic import memetic_algorithm
from environment.generator import generate_simulation_data
from environment.models import Resource
from environment.batching import split_into_batches
from metrics.metrics import evaluate_allocation
from problem.allocation_problem import AllocationProblem

RESULTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
ALGORITHMS = list(BASELINES) + ["GA", "MA"]
BATCH_SIZE = 10
SEEDS = [1, 2, 3]


def run_algorithm(problem, algo, params, seed):
    if algo == "GA":
        return genetic_algorithm(problem, seed=seed, **params)["best_chromosome"]
    if algo == "MA":
        return memetic_algorithm(problem, seed=seed, **params)["best_chromosome"]
    return BASELINES[algo](problem, random.Random(seed))


def solve_in_batches(tasks, resources, algo, params, seed):
    """Allocate the tasks batch by batch and return one server id per task."""
    busy = [0.0] * len(resources)        # when each server becomes free
    used_memory = [0] * len(resources)   # memory already taken by earlier batches
    allocation = []
    for k, batch in enumerate(split_into_batches(tasks, BATCH_SIZE)):
        left = [Resource(r.res_id, r.mips, r.cost_per_mips, max(0, r.memory_capacity - used_memory[i]))
                for i, r in enumerate(resources)]
        problem = AllocationProblem(batch, left, init_busy=busy)
        batch_allocation = run_algorithm(problem, algo, params, seed + k)
        busy = problem.performance(batch_allocation)[2]
        for task, server_id in zip(batch, batch_allocation):
            used_memory[server_id] += task.memory_required
        allocation += batch_allocation
    return allocation


def run_one(experiment, n_tasks, n_servers, seed, algo, params=None, param="", value=""):
    tasks, resources = generate_simulation_data(num_tasks=n_tasks, num_resources=n_servers, seed=seed)
    start = time.time()
    allocation = solve_in_batches(tasks, resources, algo, params or {}, seed)
    runtime = time.time() - start

    # evaluate the whole allocation on the full workload (tasks in the same order as the batches)
    ordered = sorted(tasks, key=lambda t: (t.arrival_time, t.task_id))
    result = evaluate_allocation(AllocationProblem(ordered, resources), allocation)
    return {"experiment": experiment, "n_tasks": n_tasks, "n_servers": n_servers, "seed": seed,
            "algorithm": algo, "param": param, "value": value, "runtime_s": round(runtime, 2),
            "total_cost": result["total_cost"], "avg_response_time": result["avg_response_time"],
            "load_imbalance": result["load_imbalance"], "fitness": result["fitness"],
            "feasible": result["feasible"]}


def save(rows, name):
    os.makedirs(RESULTS, exist_ok=True)
    path = os.path.join(RESULTS, name + ".csv")
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print("saved", path, flush=True)


def main():
    # 1. different workload sizes
    rows = [run_one("workload", n, 5, s, a, param="n_tasks", value=n)
            for n in [20, 40, 60, 80] for s in SEEDS for a in ALGORITHMS]
    save(rows, "workload")

    # 2. robustness to the number of servers
    rows = [run_one("robustness", 50, m, s, a, param="n_servers", value=m)
            for m in [3, 5, 8, 12] for s in SEEDS for a in ALGORITHMS]
    save(rows, "robustness")

    # 3. different GA / MA settings (one parameter changed at a time)
    settings = [("population_size", [20, 50, 100], ["GA", "MA"]),
                ("mutation_rate", [0.05, 0.1, 0.3], ["GA", "MA"]),
                ("local_search_rate", [0.0, 0.1, 0.3, 1.0], ["MA"])]
    rows = [run_one("config", 40, 5, s, a, {p: v}, p, v)
            for p, values, algos in settings for v in values for a in algos for s in SEEDS]
    save(rows, "config")


if __name__ == "__main__":
    main()
