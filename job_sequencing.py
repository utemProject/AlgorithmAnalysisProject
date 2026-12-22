# job_sequencing.py
# Part 1: Greedy Job Sequencing Algorithm for Smart Food Bank Rescue (SDG 12)


def schedule_food_batches(batches):
  """
    Schedules donated food batches to maximize total meals saved before expiry.
    Each delivery slot is 1 hour, and the van can only deliver 1 batch per hour.

    Args:
        batches (list[dict]): List of food batch dictionaries with keys:
            batch_id (str), food_name (str), deadline_hr (int),
            meals_saved (int), weight_kg (int)

    Returns:
        dict: Standardized output containing:
            schedule (list[dict]), missed_batches (list[dict]),
            total_meals_saved (int), total_weight_kg (int)
    """
  # Edge case: no batches donated
  if not batches:
    return {
        "schedule": [],
        "missed_batches": [],
        "total_meals_saved": 0,
        "total_weight_kg": 0,
    }

  # 1. Greedy step: sort batches by meals_saved descending (highest impact first)
  # Time: O(n log n) using Python's Timsort
  sorted_batches = sorted(
      batches, key=lambda b: b["meals_saved"], reverse=True
  )

  # 2. Create hourly time slots up to the latest expiry deadline
  # Index 0 = Hour 1, Index 1 = Hour 2, ...
  max_deadline = max(b["deadline_hr"] for b in sorted_batches)
  slots = [None] * max_deadline

  missed_batches = []
  total_meals_saved = 0
  total_weight_kg = 0

  # 3. Assign each batch to the latest free slot <= its deadline
  for batch in sorted_batches:
    placed = False
    # Start checking from (deadline - 1) down to 0
    for slot_idx in range(batch["deadline_hr"] - 1, -1, -1):
      if slots[slot_idx] is None:
        slots[slot_idx] = batch
        total_meals_saved += batch["meals_saved"]
        total_weight_kg += batch["weight_kg"]
        placed = True
        break

    if not placed:
      missed_batches.append(batch)

  # 4. Format the occupied slots in chronological order (Hour 1, Hour 2, ...)
  schedule = []
  for idx, batch in enumerate(slots):
    if batch is not None:
      schedule.append({"slot_hr": idx + 1, "batch": batch})

  return {
      "schedule": schedule,
      "missed_batches": missed_batches,
      "total_meals_saved": total_meals_saved,
      "total_weight_kg": total_weight_kg,
  }


def print_rescue_plan(result):
  """Prints a clean, readable summary of the scheduled food rescue."""
  print("\n=== FOOD RESCUE SCHEDULE (GREEDY JOB SEQUENCING) ===")
  if not result["schedule"]:
    print("No batches scheduled.")
    return

  print(
      f"{'Hour':<6} {'ID':<5} {'Food Item':<20} {'Deadline':<10} {'Meals':<8}"
      f" {'Weight (kg)'}"
  )
  print("-" * 65)
  for entry in result["schedule"]:
    b = entry["batch"]
    print(
        f"Hr {entry['slot_hr']:<3} {b['batch_id']:<5} {b['food_name']:<20} "
        f"{b['deadline_hr']} hr(s)   {b['meals_saved']:<8} {b['weight_kg']}"
    )

  print("-" * 65)
  print(f"Total Meals Saved : {result['total_meals_saved']}")
  print(f"Total Weight (kg) : {result['total_weight_kg']} kg (passed to DP)")

  if result["missed_batches"]:
    missed_names = ", ".join(b["food_name"] for b in result["missed_batches"])
    print(f"Missed/Expired    : {missed_names}")


# Standalone test block (won't run when imported by main.py)
if __name__ == "__main__":
  sample_batches = [
      {
          "batch_id": "B1",
          "food_name": "Fresh Milk",
          "deadline_hr": 2,
          "meals_saved": 40,
          "weight_kg": 5,
      },
      {
          "batch_id": "B2",
          "food_name": "Wholemeal Bread",
          "deadline_hr": 1,
          "meals_saved": 25,
          "weight_kg": 3,
      },
      {
          "batch_id": "B3",
          "food_name": "Leafy Vegetables",
          "deadline_hr": 2,
          "meals_saved": 30,
          "weight_kg": 4,
      },
      {
          "batch_id": "B4",
          "food_name": "Greek Yogurt",
          "deadline_hr": 3,
          "meals_saved": 50,
          "weight_kg": 6,
      },
      {
          "batch_id": "B5",
          "food_name": "Bananas",
          "deadline_hr": 3,
          "meals_saved": 15,
          "weight_kg": 2,
      },
  ]

  result = schedule_food_batches(sample_batches)
  print_rescue_plan(result)