"""Makes SIMULATED mosquito trap readings (this is not real field data).

Each trap records one count per hour for 7 days = 168 readings.
A reading is a whole number from 0 to 15, where 15 means "15 or more".
"""
import csv
import math
import random

HOURS_PER_WEEK = 7 * 24
MAX_COUNT = 15
# Assumed average catch per hour: more in the morning and late afternoon.
HOURLY_RATE = [0.1] * 6 + [0.6, 1.2, 1.5, 1.0] + [0.4] * 6 + [1.2, 1.8, 1.5, 0.7] + [0.1] * 4


def poisson(rate, rng):
    """Random count with the given average (Knuth's method)."""
    limit, count, product = math.exp(-rate), 0, rng.random()
    while product > limit:
        count += 1
        product *= rng.random()
    return count


def make_week(traps, seed):
    """Return {trap name: list of 168 hourly counts}."""
    rng = random.Random(seed)
    week = {}
    for number in range(1, traps + 1):
        busy = rng.choice([0.3, 0.6, 1.0, 1.0, 2.0])   # some places have more mosquitoes
        week[f"TRAP-{number:02d}"] = [
            min(MAX_COUNT, poisson(HOURLY_RATE[hour % 24] * busy, rng))
            for hour in range(HOURS_PER_WEEK)
        ]
    return week


def save_csv(week, path):
    with open(path, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["trap", "hour", "count"])
        for trap, readings in week.items():
            for hour, count in enumerate(readings):
                writer.writerow([trap, hour, count])


def load_csv(path):
    week = {}
    with open(path, newline="") as file:
        for row in csv.DictReader(file):
            week.setdefault(row["trap"], []).append(int(row["count"]))
    return week
