def split_into_batches(tasks, batch_size):
    
    ordered = sorted(tasks, key=lambda t: (t.arrival_time, t.task_id))
    return [ordered[i:i + batch_size] for i in range(0, len(ordered), batch_size)]


if __name__ == "__main__":
    # Run all experiments (dynamic allocation in batches), then make the charts and summary.
    # The results are saved in the "results" folder.
    from experiments import run_experiments, plots

    run_experiments.main()
    plots.main()
