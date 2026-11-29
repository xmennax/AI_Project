import random


class AllocationProblem:
    def __init__(self, tasks, resources,init_busy = None):
        self.tasks = tasks
        self.resources = resources
        self.init_busy = list(init_busy) if init_busy is not None else [0.0] * len(resources)
        reference = [i % len(resources) for i in range(len(tasks))]
        self.ref_cost, self.ref_time, _ = self.performance(reference)

    def random_chromosome(self, rng=random):
        chromosome = [rng.randrange(len(self.resources)) for _ in self.tasks]
        return self.repair(chromosome, rng)

    def initialize_population(self, size, rng=random):
        return [self.random_chromosome(rng) for _ in range(size)]

    def memory_used(self, chromosome):
        used = [0] * len(self.resources)
        for task, server_id in zip(self.tasks, chromosome):
            used[server_id] += task.memory_required
        return used

    def memory_excess(self, chromosome):
        excess = 0
        for used, server in zip(self.memory_used(chromosome), self.resources):
            excess += max(0, used - server.memory_capacity)
        return excess

    def repair(self, chromosome, rng=random):
        fixed = list(chromosome)
        used = self.memory_used(fixed)
        caps = [s.memory_capacity for s in self.resources]
        order = list(range(len(fixed)))
        rng.shuffle(order)
        for i in order:
            cur, mem = fixed[i], self.tasks[i].memory_required
            if used[cur] <= caps[cur]:
                continue
            options = [j for j in range(len(caps)) if used[j] + mem <= caps[j]]
            if options:
                new = rng.choice(options)
                fixed[i] = new
                used[cur] -= mem
                used[new] += mem
        return fixed
    def performance(self, chromosome):
        busy = list(self.init_busy)  
        total_cost = 0.0
        total_response = 0.0
        for task, server_id in zip(self.tasks, chromosome):
            server = self.resources[server_id]
           
            start = max(busy[server_id], task.arrival_time)
            busy[server_id] = start + task.execution_length / (server.mips * task.cpu_required)
            total_response += busy[server_id] - task.arrival_time
            total_cost += task.execution_length * server.cost_per_mips
        return total_cost, total_response / len(self.tasks), busy

    def evaluate(self, chromosome):
        cost, response_time, busy = self.performance(chromosome)
        average = sum(busy) / len(busy)
        variance = sum((b - average) ** 2 for b in busy) / len(busy)
        imbalance = variance ** 0.5 / average
        fitness = (0.4 * cost / self.ref_cost
                   + 0.4 * response_time / self.ref_time
                   + 0.2 * imbalance)
        excess = self.memory_excess(chromosome)
        if excess > 0:
            fitness += 1000 + excess

        makespan = max(busy)
        utilization = sum(busy) / (len(busy) * makespan) if makespan > 0 else 0.0
 
        return {
            "fitness": fitness,
            "total_cost": cost,
            "avg_response_time": response_time,
            "load_imbalance": imbalance,
            "makespan": makespan,
            "resource_utilization": utilization,
            "memory_excess": excess,
            "feasible": excess == 0,
        }

    def fitness(self, chromosome):
        return self.evaluate(chromosome)["fitness"]