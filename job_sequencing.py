# Part 1: Greedy Job Sequencing Algorithm for Smart Food Bank Rescue (SDG 12)

# planning which food batch to be rescued first 
def schedule_food_batches(batches):
  """
    Schedules which donated food to be delivered first so can save most food from expired.
    Each delivery slot is 1 hour.
    The van can only deliver 1 batch per hour.

    Arguments:
        batches (list[dict]) : A list of food batches. Each batch has:
            batch_id (str)
            food_name (str)
            deadline_hr (int)
            meals_saved (int)
            weight_kg (int)

    Returns:
        dict containing:
            schedule (list[dict])  
            missed_batches (list[dict])
            total_meals_saved (int)
            total_weight_kg (int)
   """
    
  # if no batch, return empty
  if not batches:
    return {
        "schedule": [],
        "missed_batches": [],
        "total_meals_saved": 0,
        "total_weight_kg": 0,
    }

  # Step 1 is line up the food batches from most meals to fewest meals saved,
  # so we can prioritize the batch that saves the most meals first [greedy algorithm]
  # Time complexity: O(n log n) (fast even the food batches is a loy) [Timsort]
  # take the batch list and ask for the meals saved amount and then sort it in desc order
  sorted_batches = sorted(batches, key=lambda b: b["meals_saved"], reverse=True)

  # Step 2 is create one empty delivery slot for each hour (follow maximum deadline hours)
  # choose the highest deadline hour
  max_deadline = max(b["deadline_hr"] for b in sorted_batches)
  # create the slots based on the max deadline hour
  slots = [None] * max_deadline

  missed_batches = []
  total_meals_saved = 0
  total_weight_kg = 0

  # Step 3 is assigning the batch to the slot
  for batch in sorted_batches:
    placed = False
    # from backward to front
    for slot_index in range(batch["deadline_hr"] - 1, -1, -1):
      # if the slot is empty
      if slots[slot_index] is None:
        slots[slot_index] = batch
        total_meals_saved += batch["meals_saved"]
        total_weight_kg += batch["weight_kg"]
        placed = True
        break
        
    if not placed:
      missed_batches.append(batch)

  # Step 4 is make a list of the food being delivered in a chronological order (1, 2, 3)
  schedule = []
  for index, batch in enumerate(slots):
    if batch is not None:
      schedule.append({"slot_hr": index + 1, "batch": batch})

  return {
      "schedule": schedule,
      "missed_batches": missed_batches,
      "total_meals_saved": total_meals_saved,
      "total_weight_kg": total_weight_kg,
  }

# print the food rescue schedule
def print_rescue_plan(result):
  print("\n=== FOOD RESCUE SCHEDULE (GREEDY JOB SEQUENCING) ===")
  # if empty
  if not result["schedule"]:
    print("No batches scheduled.")
    return

  print(f"{'Hour':<8} {'ID':<5} {'Food Item':<20} {'Deadline':<10} {'Meals':<8} {'Weight (kg)'}")
  print("-" * 65)
  for row in result["schedule"]:
    b = row["batch"]
    print(f"Hour {row['slot_hr']:<3} {b['batch_id']:<5} {b['food_name']:<20} {b['deadline_hr']} hour(s)  {b['meals_saved']:<8} {b['weight_kg']}")

  print("-" * 65)
  print(f"Total Meals Saved : {result['total_meals_saved']}")
  print(f"Total Weight (kg) : {result['total_weight_kg']} kg (passed to DP)")

  if result["missed_batches"]:
    missed_names = ", ".join(b["food_name"] for b in result["missed_batches"])
    print(f"Missed/Expired    : {missed_names}")


# test data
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