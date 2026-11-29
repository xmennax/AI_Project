import random
import math
from environment.models import Task, Resource


def generate_simulation_data(num_tasks=30, num_resources=5,seed = None , arrival_horizon = 50.0):
    rng = random.Random(seed) if seed is not None else random
    tasks = []
    for i in range(num_tasks):
        cpu = rng.randint(1, 4)
        mem = rng.randint(1, 8)
        length = rng.randint(100, 1000)
        arrival = round(rng.uniform(0, arrival_horizon), 2)
        tasks.append(Task(i, cpu, mem, length,arrival))
    demand = sum(t.memory_required for t in tasks)
    base = max(8, math.ceil(1.4 * demand / num_resources))
    resources = []
    for j in range(num_resources):
        mips = rng.choice([50, 100, 150, 200, 250])
        cost = round(rng.uniform(0.5, 2.5), 2)
        mem_cap = math.ceil(base * rng.choice([1.0, 1.25, 1.5]))
        resources.append(Resource(j, mips, cost, mem_cap))
 
    return tasks, resources