# benchmark.py
# Member 3: Empirical validation of Big-O complexity using time.perf_counter()
#
# Job Sequencing (Greedy):  best O(n log n) | average O(n log n + n*d) | worst O(n^2)
# Coin Denomination (DP):   Theta(k * W) in every case (k = number of crate sizes)
#
# Outputs:
#   benchmark_results.csv          raw averaged timings (for the report tables)
#   job_sequencing_growth.png      best / average / worst growth curves
#   coin_change_growth.png         linear growth in W, for two values of k

import csv
import platform
import random
import sys
import time

import matplotlib
matplotlib.use("Agg")  # save plots to file without opening a window
import matplotlib.pyplot as plt

from job_sequencing import schedule_food_batches
from coin_change_dp import pack_crates_dp

SEED = 42
REPEATS = 5  # runs per input size; the average is reported

JOB_SIZES = [100, 500, 1000, 2500, 5000]
JOB_CASES = ["best", "average", "worst"]

WEIGHT_SIZES = [500, 2000, 5000, 10000, 20000]
CRATE_SETS = {
    "k=3 crates [1,3,4]": [1, 3, 4],
    "k=6 crates [1,3,4,5,7,10]": [1, 3, 4, 5, 7, 10],
}

# Input generators
def make_batches(n, case):
  """
    Creates n synthetic food batches.

    best    -> deadlines are a shuffled 1..n: every batch finds its own
               deadline slot free on the first check  => O(n log n)
    average -> random deadlines in 1..n                 => between the two
    worst   -> every deadline = n: the i-th batch scans i occupied slots
               before finding a free one                => O(n^2)
  """
  if case == "best":
    deadlines = list(range(1, n + 1))
    random.shuffle(deadlines)
  elif case == "average":
    deadlines = [random.randint(1, n) for _ in range(n)]
  elif case == "worst":
    deadlines = [n] * n
  else:
    raise ValueError(f"Unknown case: {case}")

  return [
      {
          "batch_id": f"B{i}",
          "food_name": "Synthetic Batch",
          "deadline_hr": deadlines[i],
          "meals_saved": random.randint(1, 500),
          "weight_kg": random.randint(1, 20),
      }
      for i in range(n)
  ]


# Timing helper
def time_it(func, *args, repeats=REPEATS):
  """Returns the average wall-clock seconds of func(*args) over `repeats` runs."""
  total = 0.0
  for _ in range(repeats):
    start = time.perf_counter()
    func(*args)
    total += time.perf_counter() - start
  return total / repeats

# Benchmarks
def benchmark_job_sequencing():
  results = {case: [] for case in JOB_CASES}
  print("\n[Job Sequencing - Greedy]")
  print(f"{'n':>7} | " + " | ".join(f"{c:>12}" for c in JOB_CASES))
  for n in JOB_SIZES:
    row = []
    for case in JOB_CASES:
      batches = make_batches(n, case)  # generated BEFORE timing starts
      avg = time_it(schedule_food_batches, batches)
      results[case].append(avg)
      row.append(avg)
    print(f"{n:>7} | " + " | ".join(f"{t:>11.6f}s" for t in row))
  return results


def benchmark_coin_change():
  results = {label: [] for label in CRATE_SETS}
  print("\n[Coin Denomination - DP]")
  print(f"{'W (kg)':>7} | " + " | ".join(f"{l:>26}" for l in CRATE_SETS))
  for w in WEIGHT_SIZES:
    row = []
    for label, crates in CRATE_SETS.items():
      avg = time_it(pack_crates_dp, w, crates)
      results[label].append(avg)
      row.append(avg)
    print(f"{w:>7} | " + " | ".join(f"{t:>25.6f}s" for t in row))
  return results


# Output: CSV + plots
def save_csv(job_results, dp_results, path="benchmark_results.csv"):
  with open(path, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["algorithm", "case", "input_size", "avg_seconds", "repeats"])
    for case, times in job_results.items():
      for n, t in zip(JOB_SIZES, times):
        writer.writerow(["job_sequencing", case, n, f"{t:.8f}", REPEATS])
    for label, times in dp_results.items():
      for w, t in zip(WEIGHT_SIZES, times):
        writer.writerow(["coin_change_dp", label, w, f"{t:.8f}", REPEATS])
  print(f"\nSaved raw results -> {path}")


def scaled_curve(xs, ys, shape):
  """
    Theoretical reference curve c * f(x), with c chosen so the curve passes
    through the LAST measured point. If the measured points follow the
    dashed line, the theoretical Big-O is confirmed.
  """
  fx = [shape(x) for x in xs]
  c = ys[-1] / fx[-1]
  return [c * v for v in fx]


def plot_job_sequencing(results, path="job_sequencing_growth.png"):
  import math
  styles = {"best": "tab:green", "average": "tab:blue", "worst": "tab:red"}
  plt.figure(figsize=(8, 5))
  for case in JOB_CASES:
    plt.plot(JOB_SIZES, results[case], marker="o", color=styles[case],
             label=f"Measured - {case} case")

  plt.plot(JOB_SIZES, scaled_curve(JOB_SIZES, results["worst"], lambda n: n * n),
           linestyle="--", color="tab:red", alpha=0.6, label="Theory O(n²) (worst)")
  plt.plot(JOB_SIZES, scaled_curve(JOB_SIZES, results["best"], lambda n: n * math.log2(n)),
           linestyle="--", color="tab:green", alpha=0.6, label="Theory O(n log n) (best)")

  plt.title("Greedy Job Sequencing: Runtime Growth (Food Batch Rescue)")
  plt.xlabel("Number of donated food batches (n)")
  plt.ylabel(f"Average execution time (s), {REPEATS} runs")
  plt.legend()
  plt.grid(True, alpha=0.3)
  plt.tight_layout()
  plt.savefig(path, dpi=150)
  plt.close()
  print(f"Saved plot -> {path}")


def plot_coin_change(results, path="coin_change_growth.png"):
  colors = ["tab:blue", "tab:orange"]
  plt.figure(figsize=(8, 5))
  for color, (label, times) in zip(colors, results.items()):
    plt.plot(WEIGHT_SIZES, times, marker="o", color=color, label=f"Measured - {label}")
    plt.plot(WEIGHT_SIZES, scaled_curve(WEIGHT_SIZES, times, lambda w: w),
             linestyle="--", color=color, alpha=0.6, label=f"Theory Θ(k·W) - {label.split()[0]}")

  plt.title("DP Coin Denomination: Runtime Growth (Eco-Crate Packing)")
  plt.xlabel("Total rescued food weight W (kg)")
  plt.ylabel(f"Average execution time (s), {REPEATS} runs")
  plt.legend()
  plt.grid(True, alpha=0.3)
  plt.tight_layout()
  plt.savefig(path, dpi=150)
  plt.close()
  print(f"Saved plot -> {path}")


def print_environment():
  """Hardware/software details to quote in the report."""
  print("=== Benchmark environment ===")
  print(f"Python   : {sys.version.split()[0]}")
  print(f"OS       : {platform.system()} {platform.release()}")
  print(f"CPU      : {platform.processor() or platform.machine()}")
  print(f"Repeats  : {REPEATS} runs per size (average reported)")
  print(f"Seed     : {SEED}")


def main():
  random.seed(SEED)
  print_environment()
  job_results = benchmark_job_sequencing()
  dp_results = benchmark_coin_change()
  save_csv(job_results, dp_results)
  plot_job_sequencing(job_results)
  plot_coin_change(dp_results)
  print("\nDone.")


if __name__ == "__main__":
  main()