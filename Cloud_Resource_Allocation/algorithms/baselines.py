import random

def _fits(problem, task, server_id, used):
    server = problem.resources[server_id]
    return used[server_id] + task.memory_required <= server.memory_capacity

def _least_overflow(problem, task, used):
    return min(
        range(len(problem.resources)),
        key=lambda j: used[j] + task.memory_required - problem.resources[j].memory_capacity,
    )

def random_allocation(problem, rng=None):
    if rng is None:
        rng = random
    used = [0] * len(problem.resources)
    allocation = []
    for task in problem.tasks:
        options = [j for j in range(len(problem.resources)) if _fits(problem, task, j, used)]
        if options:
            server_id = rng.choice(options)
        else:
            server_id = _least_overflow(problem, task, used)
        used[server_id] += task.memory_required
        allocation.append(server_id)
    return allocation

def round_robin(problem, rng=None):
    n = len(problem.resources)
    used = [0] * n
    allocation = []
    turn = 0                                   
    for task in problem.tasks:
        server_id = None
        for step in range(n):                  
            candidate = (turn + step) % n
            if _fits(problem, task, candidate, used):
                server_id = candidate
                break
        if server_id is None:
            server_id = _least_overflow(problem, task, used)
        used[server_id] += task.memory_required
        allocation.append(server_id)
        turn = (server_id + 1) % n    
    return allocation

def first_fit(problem, rng=None):
    used = [0] * len(problem.resources)
    allocation = []
    for task in problem.tasks:
        server_id = None
        for j in range(len(problem.resources)):
            if _fits(problem, task, j, used):
                server_id = j
                break
        if server_id is None:
            server_id = _least_overflow(problem, task, used)
        used[server_id] += task.memory_required
        allocation.append(server_id)
    return allocation

BASELINES = {
    "Random": random_allocation,
    "Round Robin": round_robin,
    "First Fit": first_fit,
}
