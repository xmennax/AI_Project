def split_into_batches(tasks, batch_size):
    
    ordered = sorted(tasks, key=lambda t: (t.arrival_time, t.task_id))
    return [ordered[i:i + batch_size] for i in range(0, len(ordered), batch_size)]
