# Analysis

Setting: dynamic allocation. Tasks arrive over time and are handled in batches of 10 (`split_into_batches` in `main.py`). Each batch starts from the servers' busy times and remaining memory left by the previous batches. Data is simulated, 3 random instances per setting, baselines are Random, Round Robin and First Fit. Fitness = 0.4 cost + 0.4 response time + 0.2 load imbalance (lower is better). The numbers are in `summary.txt` and the charts are `workload.png`, `robustness.png`, `config.png`. To reproduce: `python -m experiments.run_experiments`, then `python -m experiments.plots` (about 1 minute).

## Findings

1. **GA and MA are better than all baselines.** At 20-80 tasks their fitness is about 0.46-0.67, while Round Robin is 0.81-0.87, Random 0.73-1.12 and First Fit 1.18-2.41. Their response time also grows much more slowly: at 80 tasks it is about 2.1-2.2 for GA/MA against 6.5-37.5 for the baselines. In total cost the GA/MA advantage is clear in most cases, but at 60 tasks First Fit (37,986) and Random (39,008) are close to the GA (39,205) and MA (38,159).
2. **GA and MA give almost the same result in this dynamic setting.** Their fitness differs by 0.01 or less at every workload size, and sometimes the GA is slightly better. Each batch has only 10 tasks, so the GA already finds a good solution for it and local search adds little. The MA is slower (1.3 s against 0.13 s at 80 tasks).
3. **Robustness.** When the number of tasks goes from 20 to 80, or the number of servers from 3 to 12, GA and MA stay clearly better than the baselines. The baselines' response time grows a lot with more tasks (First Fit goes from 3.7 to 37.5), while GA/MA stay between 1.3 and 2.7. More servers reduce the cost of GA/MA (about 38,000 with 3 servers to 29,000 with 12).
4. **GA/MA settings** (`config.png`). The differences are very small (all fitness values are between 0.552 and 0.570; note that the y-axes of the charts are zoomed in). The only visible effect is that a population of 20 is slightly worse than 50 or 100, and that using no local search (rate 0) is slightly worse for the MA (0.559 against 0.553 at rate 0.3).

## Limitations

- Simulated data and only 3 instances per setting, so very small differences (like GA vs MA) are not reliable.
- Only batches of 10 tasks were tested; the batch size was not varied.
- No run broke a memory limit (0 of 168), but the generator gives servers fairly large memory.
