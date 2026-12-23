# main.py
# Smart Food Bank Rescue & Zero-Waste Packaging System (SDG 12)
# Member 3: CLI integration that connects Part 1 (Greedy) -> Part 2 (DP)

import csv
import os

from job_sequencing import schedule_food_batches, print_rescue_plan
from coin_change_dp import pack_crates_dp, print_packing_plan

DEFAULT_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_data.csv")
DEFAULT_CRATES = [1, 3, 4]
REQUIRED_KEYS = ["batch_id", "food_name", "deadline_hr", "meals_saved", "weight_kg"]
INT_KEYS = ["deadline_hr", "meals_saved", "weight_kg"]


# Data loading
def load_batches_from_csv(filepath):
  """
    Reads food batches from a CSV file and converts numeric columns to int.

    Returns:
        list[dict]: batches in the format expected by schedule_food_batches().

    Raises:
        FileNotFoundError: if the file does not exist.
        ValueError: if a column is missing or a value is invalid.
  """
  batches = []
  with open(filepath, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    missing = [k for k in REQUIRED_KEYS if k not in (reader.fieldnames or [])]
    if missing:
      raise ValueError(f"CSV is missing column(s): {', '.join(missing)}")

    # Line 1 is the header, so data rows start at line 2
    for line_no, row in enumerate(reader, start=2):
      batch = {
          "batch_id": row["batch_id"].strip(),
          "food_name": row["food_name"].strip(),
      }
      for key in INT_KEYS:
        try:
          batch[key] = int(row[key])
        except (TypeError, ValueError):
          raise ValueError(
              f"Line {line_no}: '{key}' must be a whole number, got '{row[key]}'"
          )
      _validate_batch(batch, line_no)
      batches.append(batch)
  return batches


def _validate_batch(batch, line_no=None):
  """Rejects values that make no sense in the real-world scenario."""
  where = f"Line {line_no}: " if line_no else ""
  if batch["deadline_hr"] <= 0:
    raise ValueError(f"{where}deadline_hr must be at least 1 hour.")
  if batch["meals_saved"] < 0:
    raise ValueError(f"{where}meals_saved cannot be negative.")
  if batch["weight_kg"] <= 0:
    raise ValueError(f"{where}weight_kg must be at least 1 kg.")


# Safe input helpers (CLI never crashes on bad typing)
def ask_int(prompt, min_value=None):
  """Keeps asking until the user types a valid whole number >= min_value."""
  while True:
    raw = input(prompt).strip()
    try:
      value = int(raw)
    except ValueError:
      print("  ! Please enter a whole number.")
      continue
    if min_value is not None and value < min_value:
      print(f"  ! Value must be at least {min_value}.")
      continue
    return value


def ask_crate_sizes():
  """Lets the user choose crate sizes; pressing Enter keeps the default."""
  while True:
    raw = input(f"Eco-crate sizes in kg, comma-separated [Enter = {DEFAULT_CRATES}]: ").strip()
    if raw == "":
      return list(DEFAULT_CRATES)
    try:
      sizes = sorted({int(x) for x in raw.split(",") if x.strip()})
    except ValueError:
      print("  ! Use whole numbers separated by commas, e.g. 1,3,4")
      continue
    if not sizes or any(s <= 0 for s in sizes):
      print("  ! Crate sizes must be positive whole numbers.")
      continue
    return sizes


def enter_batches_manually():
  """Builds a batch list from keyboard input."""
  count = ask_int("How many food batches were donated? ", min_value=1)
  batches = []
  for i in range(1, count + 1):
    print(f"\n-- Batch {i} of {count} --")
    name = input("  Food name: ").strip() or f"Batch {i}"
    batches.append({
        "batch_id": f"B{i}",
        "food_name": name,
        "deadline_hr": ask_int("  Hours until it spoils (deadline): ", min_value=1),
        "meals_saved": ask_int("  Meals it can provide: ", min_value=0),
        "weight_kg": ask_int("  Weight (kg): ", min_value=1),
    })
  return batches


# Pipeline: Part 1 -> Part 2
def run_pipeline(batches, crate_sizes):
  """Runs Greedy scheduling, then DP packing on the rescued weight."""
  # Part 1: Greedy Job Sequencing decides which batches are rescued
  rescue = schedule_food_batches(batches)
  print_rescue_plan(rescue)

  # Part 2: DP packs ONLY the rescued batches' total weight
  total_weight = rescue["total_weight_kg"]
  try:
    pack = pack_crates_dp(total_weight, crate_sizes)
  except ValueError as err:
    print(f"\nPacking error: {err}")
    return rescue, None
  print_packing_plan(total_weight, crate_sizes, pack)

  # Greedy packer can fail even when DP succeeds (e.g. crates [3,4], 6 kg)
  if pack["possible"] and total_weight > 0 and not pack["greedy_crates"]:
    print("Greedy baseline FAILED to pack exactly - DP still found a zero-waste packing!")

  print_summary(batches, rescue, pack)
  return rescue, pack


def print_summary(batches, rescue, pack):
  """One-glance SDG 12 impact summary."""
  print("\n=== SDG 12 IMPACT SUMMARY ===")
  print(f"Batches donated   : {len(batches)}")
  print(f"Batches rescued   : {len(rescue['schedule'])}")
  print(f"Batches expired   : {len(rescue['missed_batches'])}")
  print(f"Meals rescued     : {rescue['total_meals_saved']}")
  if pack is None or not pack["possible"]:
    print("Eco-crates used   : n/a (no exact zero-waste packing)")
  else:
    print(f"Eco-crates used   : {pack['min_crates']}")
    if pack["crates_saved"] > 0:
      print(f"Crates saved vs greedy packing: {pack['crates_saved']}")


def run_dp_proof():
  """Classic counter-example: 6 kg with {1,3,4} -> Greedy 3 crates, DP 2."""
  print("\nDemo: why Dynamic Programming beats a Greedy guess for packing")
  crates = [1, 3, 4]
  print_packing_plan(6, crates, pack_crates_dp(6, crates))


# CLI menu
MENU = """
==============================================================
   SMART FOOD BANK RESCUE & ZERO-WASTE PACKAGING (SDG 12)
==============================================================
 1) Run with sample supermarket donations (sample_data.csv)
 2) Enter donated batches manually
 3) Load batches from another CSV file
 4) Demo: DP vs Greedy packing proof (6 kg)
 5) Exit
--------------------------------------------------------------"""


def main():
  while True:
    print(MENU)
    choice = input("Choose an option (1-5): ").strip()

    if choice == "1":
      try:
        batches = load_batches_from_csv(DEFAULT_CSV)
      except (FileNotFoundError, ValueError) as err:
        print(f"Could not load sample data: {err}")
        continue
      run_pipeline(batches, ask_crate_sizes())

    elif choice == "2":
      batches = enter_batches_manually()
      run_pipeline(batches, ask_crate_sizes())

    elif choice == "3":
      path = input("Path to CSV file: ").strip().strip('"')
      try:
        batches = load_batches_from_csv(path)
      except (FileNotFoundError, ValueError) as err:
        print(f"Could not load file: {err}")
        continue
      run_pipeline(batches, ask_crate_sizes())

    elif choice == "4":
      run_dp_proof()

    elif choice == "5":
      print("Thank you for reducing food and packaging waste!")
      break

    else:
      print("  ! Please choose 1, 2, 3, 4 or 5.")

    input("\nPress Enter to return to the menu...")


if __name__ == "__main__":
  main()