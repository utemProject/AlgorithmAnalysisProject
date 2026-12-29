import csv
from datetime import datetime, timedelta
from pathlib import Path

HOURS_PER_WEEK = 7 * 24
MAX_COUNT = 15
# five real smart traps in Barcelona that have every hour of both weeks
TRAPS = ["ASPB 1", "ASPB 2", "ASPB 3", "ASPB 4", "ASPB 5"]
# Mondays, local time
WEEK_1, WEEK_2 = datetime(2024, 7, 22), datetime(2024, 7, 29)

def read_week(raw_path, traps, start):
    # Take one week from the real dataset, return {trap name: list of 168 hourly counts}
    end = start + timedelta(hours=HOURS_PER_WEEK)
    found = {trap: {} for trap in traps}
    with open(raw_path, newline="") as file:
        for row in csv.DictReader(file):
            if row["device_id"] in found:
                time = datetime.fromisoformat(row["hour_local"])
                if start <= time < end:
                    hour = int((time - start).total_seconds() // 3600)
                    # 15 means 15 or more
                    found[row["device_id"]][hour] = min(MAX_COUNT, int(row["aedes_female"]))
    for trap, hours in found.items():
        if len(hours) != HOURS_PER_WEEK:
            raise ValueError(f"{trap} has missing hours")
    return {trap: [hours[h] for h in range(HOURS_PER_WEEK)] for trap, hours in found.items()}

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

if __name__ == "__main__":
    # Only needed to make the two weekly files again from the full dataset
    folder = Path(__file__).parent / "data"
    raw = folder / "smart_trap_hourly.csv"
    save_csv(read_week(raw, TRAPS, WEEK_1), folder / "week1_training.csv")
    save_csv(read_week(raw, TRAPS, WEEK_2), folder / "week2_to_send.csv")
    print("Saved week1_training.csv and week2_to_send.csv")
