"""Charts and summary tables from the experiment CSVs (Member 6).

    python -m experiments.plots
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RESULTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
ALGORITHMS = ["GA", "MA", "Round Robin", "Random", "First Fit"]
COLORS = {"GA": "#257de0", "MA": "#f47230", "Round Robin": "#f2a600", "Random": "#ee7fac", "First Fit": "#008a17"}
MARKERS = {"GA": "o", "MA": "s", "Round Robin": "D", "Random": "v", "First Fit": "P"}
TITLES = {"fitness": "Fitness", "total_cost": "Total cost", "avg_response_time": "Avg response time",
          "load_imbalance": "Load imbalance", "runtime_s": "Runtime (s)"}


def draw(ax, df, x, metric, algorithms=ALGORITHMS):
    """One line per algorithm: the metric (mean over instances) against x."""
    for algo in algorithms:
        mean = df[df.algorithm == algo].groupby(x)[metric].mean()
        ax.plot(mean.index, mean.values, color=COLORS[algo], marker=MARKERS[algo], label=algo)
    ax.set_title(TITLES[metric])
    ax.set_xlabel(x.replace("_", " "))
    ax.set_xticks(sorted(df[x].unique()))
    ax.grid(color="#e7e7e7")


def save(fig, name):
    fig.legend(*fig.axes[0].get_legend_handles_labels(), loc="lower center", ncol=5)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(os.path.join(RESULTS, name), dpi=130)
    print("saved", name)


def table(df, x, metric):
    return df.pivot_table(index=x, columns="algorithm", values=metric)[ALGORITHMS].round(2).to_string()


def main():
    workload = pd.read_csv(os.path.join(RESULTS, "workload.csv"))
    robustness = pd.read_csv(os.path.join(RESULTS, "robustness.csv"))
    config = pd.read_csv(os.path.join(RESULTS, "config.csv"))

    # chart 1: different numbers of tasks
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.5))
    for ax, metric in zip(axes.flat, ["fitness", "total_cost", "avg_response_time", "runtime_s"]):
        draw(ax, workload, "n_tasks", metric, ["GA", "MA"] if metric == "runtime_s" else ALGORITHMS)
    save(fig, "workload.png")

    # chart 2: different numbers of servers
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))
    for ax, metric in zip(axes, ["fitness", "total_cost", "avg_response_time"]):
        draw(ax, robustness, "n_servers", metric)
    save(fig, "robustness.png")

    # chart 3: GA / MA settings
    parameters = list(dict.fromkeys(config.param))
    fig, axes = plt.subplots(1, len(parameters), figsize=(14, 4.2))
    for ax, p in zip(axes, parameters):
        draw(ax, config[config.param == p], "value", "fitness", ["GA", "MA"])
        ax.set_title(p.replace("_", " "))
        ax.set_xlabel("value")
        ax.set_ylabel("Fitness")
    save(fig, "config.png")

    # summary tables
    text = ["Results summary (mean over instances, lower is better)\n"]
    for name, df, x in [("number of tasks", workload, "n_tasks"), ("number of servers", robustness, "n_servers")]:
        for metric in ["fitness", "total_cost", "avg_response_time"]:
            text.append(f"{TITLES[metric]} by {name}\n{table(df, x, metric)}\n")
    runtime = workload[workload.algorithm.isin(["GA", "MA"])].pivot_table(
        index="n_tasks", columns="algorithm", values="runtime_s").round(2)
    text.append("Runtime (s) by number of tasks\n" + runtime.to_string() + "\n")
    text.append("GA / MA settings (mean fitness)\n" + config.pivot_table(
        index=["param", "value"], columns="algorithm", values="fitness").round(3).to_string() + "\n")
    all_runs = pd.concat([workload, robustness, config])
    text.append(f"Runs that broke a memory limit: {int((~all_runs.feasible).sum())} of {len(all_runs)}")
    with open(os.path.join(RESULTS, "summary.txt"), "w") as f:
        f.write("\n".join(text) + "\n")
    print("saved summary.txt")


if __name__ == "__main__":
    main()
