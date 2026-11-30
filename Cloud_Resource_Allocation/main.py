"""Cloud resource allocation with a Genetic Algorithm (GA) and a Memetic Algorithm (MA).

    python main.py

1. Shows one example: 40 tasks arrive over time and are allocated to 5 servers in batches
   of 10, by the baselines, the GA and the MA.
2. Runs all the experiments and saves the CSVs, charts and summary in the "results" folder.
"""

from experiments import plots, run_experiments


def example():
    print("Example: 40 tasks, 5 servers, tasks handled in batches of 10 (lower is better)\n")
    print(f"{'Algorithm':<13}{'Cost':>9}{'Response':>10}{'Imbalance':>11}{'Fitness':>9}")
    for algo in run_experiments.ALGORITHMS:
        r = run_experiments.run_one("example", 40, 5, 1, algo)
        print(f"{algo:<13}{r['total_cost']:>9.0f}{r['avg_response_time']:>10.2f}"
              f"{r['load_imbalance']:>11.3f}{r['fitness']:>9.3f}")


if __name__ == "__main__":
    example()
    print("\nRunning all experiments (about a minute) ...")
    run_experiments.main()
    plots.main()
