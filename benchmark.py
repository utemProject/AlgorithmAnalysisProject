"""Times both algorithms, saves CSV files and draws the growth charts."""
import csv
import math
import platform
import random
import statistics
import time
import tracemalloc
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import binomial
import huffman

OUT = Path(__file__).parent / "results"
OUT.mkdir(exist_ok=True)
RUNS = 7
BLUE, ORANGE, GREY = "#257de0", "#c2410c", "#666666"
plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e5e5e5", "figure.dpi": 200})


def timed(function, *args):
    """Median time of several runs, in milliseconds."""
    times = []
    for _ in range(RUNS):
        start = time.perf_counter()
        function(*args)
        times.append((time.perf_counter() - start) * 1000)
    return statistics.median(times)


def peak_kb(function, *args):
    tracemalloc.start()
    function(*args)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return peak / 1024


def huffman_all(readings):
    codes = huffman.build_codes(huffman.build_tree(huffman.count_symbols(readings)))
    return huffman.encode(readings, codes)


def slope(xs, ys):
    """Slope on a log-log chart: about 1 = linear, about 2 = quadratic."""
    lx, ly = [math.log(x) for x in xs], [math.log(y) for y in ys]
    mx, my = statistics.mean(lx), statistics.mean(ly)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)


def save(name, header, rows):
    with open(OUT / name, "w", newline="") as file:
        csv.writer(file).writerows([header] + rows)
    print("\n" + name, header, *rows, sep="\n")


def chart(name, xs, ys, guide, guide_label, xlabel, color):
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    scale = sum(a * b for a, b in zip(ys, guide)) / sum(b * b for b in guide)
    ax.plot(xs, [scale * g for g in guide], "--", color=GREY, lw=1.8, label=guide_label)
    ax.plot(xs, ys, "o-", color=color, lw=2, ms=7, label="Measured time")
    ax.set(xlabel=xlabel, ylabel="Time (ms)", xlim=(0, None), ylim=(0, None))
    ax.xaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / name)
    plt.close(fig)


def main():
    print(platform.platform(), "Python", platform.python_version(), "runs per point:", RUNS)
    rng = random.Random(0)

    sizes = [1_000, 5_000, 10_000, 50_000, 100_000, 250_000, 500_000]
    data = {n: [min(15, int(rng.expovariate(0.9))) for _ in range(n)] for n in sizes}
    times = [timed(huffman_all, data[n]) for n in sizes]
    save("huffman_readings.csv", ["readings_n", "median_ms", "peak_kb"],
         [[n, round(t, 3), round(peak_kb(huffman_all, data[n]), 1)] for n, t in zip(sizes, times)])
    print("slope", round(slope(sizes[1:], times[1:]), 2))
    chart("huffman_readings.png", sizes, times, sizes, "Linear guide, n", "Number of readings, n (16 symbols)", BLUE)

    symbols = [1_000, 2_000, 5_000, 10_000, 20_000, 50_000, 100_000]
    counts = {k: {s: rng.randint(1, 10 ** 6) for s in range(k)} for k in symbols}
    times = [timed(huffman.build_tree, counts[k]) for k in symbols]
    save("huffman_symbols.csv", ["symbols_k", "median_ms"], [[k, round(t, 3)] for k, t in zip(symbols, times)])
    chart("huffman_symbols.png", symbols, times, [k * math.log2(k) for k in symbols], "Guide, k log k",
          "Number of different symbols, k", BLUE)

    ns = [50, 100, 200, 400, 600, 800, 1_000]
    fixed = [timed(binomial.binomial_table, n, 8) for n in ns]
    half = [timed(binomial.binomial_table, n, n // 2) for n in ns]
    save("binomial.csv", ["n", "k=8_ms", "k=n/2_ms", "table_k=n/2_peak_kb", "one_row_k=n/2_peak_kb"],
         [[n, round(a, 3), round(b, 3), round(peak_kb(binomial.binomial_table, n, n // 2), 1),
           round(peak_kb(binomial.binomial_one_row, n, n // 2), 1)] for n, a, b in zip(ns, fixed, half)])
    print("slope k=8", round(slope(ns, fixed), 2), " slope k=n/2", round(slope(ns, half), 2))
    chart("binomial_fixed_k.png", ns, fixed, ns, "Linear guide, n", "Number of traps, n (k = 8)", ORANGE)
    chart("binomial_half_k.png", ns, half, [n * n for n in ns], "Quadratic guide, n\u00b2",
          "Number of traps, n (k = n/2)", ORANGE)

    small = [8, 12, 16, 20, 22]
    save("recursive_vs_dp.csv", ["n", "recursive_ms", "dp_ms"],
         [[n, round(timed(binomial.binomial_recursive, n, n // 2), 4),
           round(timed(binomial.binomial_table, n, n // 2), 4)] for n in small])


if __name__ == "__main__":
    main()
