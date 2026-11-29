class Task:
    def __init__(self, task_id, cpu_required, memory_required, execution_length,arrival_time=0.0):
        self.task_id = task_id
        self.cpu_required = cpu_required
        self.memory_required = memory_required
        self.execution_length = execution_length
        self.arrival_time = arrival_time


class Resource:
    def __init__(self, res_id, mips, cost_per_mips, memory_capacity):
        self.res_id = res_id
        self.mips = mips
        self.cost_per_mips = cost_per_mips
        self.memory_capacity = memory_capacity