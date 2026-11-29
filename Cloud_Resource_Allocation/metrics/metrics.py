import numbers
import random
from environment.generator import generate_simulation_data
from problem.allocation_problem import AllocationProblem

def check_format(problem, allocation):
    problems = []

    if len(allocation) != len(problem.tasks):
        problems.append(
            f"allocation has {len(allocation)} entries but there are {len(problem.tasks)} tasks"
        )
        return problems

    for i, server_id in enumerate(allocation):
        if not isinstance(server_id, numbers.Integral):
            problems.append(f"task {i} has server id {server_id!r} which is not an integer")
    if problems:
        return problems

    for i, server_id in enumerate(allocation):
        if not (0 <= server_id < len(problem.resources)):
            problems.append(f"task {i} uses server {server_id} which does not exist")
    return problems


def check_constraints(problem, allocation):
    violations = check_format(problem, allocation)
    if violations:
        return False, violations
    used = problem.memory_used(allocation)
    for server, mem in zip(problem.resources, used):
        if mem > server.memory_capacity:
            violations.append(
                f"server {server.res_id}: memory {mem} > capacity {server.memory_capacity}"
            )

    return len(violations) == 0, violations


def resource_utilization(problem, allocation):
    _, _, busy = problem.performance(allocation)
    makespan = max(busy)
    time_util = sum(b / makespan for b in busy) / len(busy) if makespan > 0 else 0.0

    used = problem.memory_used(allocation)
    mem_util = sum(
        (u / s.memory_capacity) if s.memory_capacity > 0 else 0.0
        for u, s in zip(used, problem.resources)
    ) / len(used)
    return time_util, mem_util


def evaluate_allocation(problem, allocation):
    format_problems = check_format(problem, allocation)
    if format_problems:
        return {"feasible": False, "violations": format_problems}
    is_valid, violations = check_constraints(problem, allocation)

    base = problem.evaluate(allocation) 
    _, _, busy = problem.performance(allocation)
    time_util, mem_util = resource_utilization(problem, allocation)

    return {
        "feasible": is_valid,
        "violations": violations,
        "total_cost": base["total_cost"],
        "avg_response_time": base["avg_response_time"],
        "makespan": max(busy),
        "time_utilization": time_util,
        "memory_utilization": mem_util,
        "load_imbalance": base["load_imbalance"],
        "fitness": base["fitness"],
    }

def print_report(name, result):
    """Pretty print for one algorithm."""
    print(f"--- {name} ---")
    if "total_cost" not in result:
        print("INVALID:", result["violations"])
        return
    print(f"feasible           : {result['feasible']}")
    print(f"total cost         : {result['total_cost']:.2f}")
    print(f"avg response time  : {result['avg_response_time']:.2f}")
    print(f"makespan           : {result['makespan']:.2f}")
    print(f"time utilization   : {result['time_utilization']:.2f}")
    print(f"memory utilization : {result['memory_utilization']:.2f}")
    print(f"load imbalance     : {result['load_imbalance']:.3f}")
    print(f"fitness            : {result['fitness']:.3f}")
    for v in result["violations"]:
        print("VIOLATION:", v)

if __name__ == "__main__":

    random.seed(1)
    tasks, resources = generate_simulation_data(num_tasks=30, num_resources=5)
    problem = AllocationProblem(tasks, resources)

    valid_alloc = problem.random_chromosome()
    print_report("random valid-ish allocation", evaluate_allocation(problem, valid_alloc))

    bad_alloc = [0] * len(tasks)
    print_report("all tasks on server 0", evaluate_allocation(problem, bad_alloc))