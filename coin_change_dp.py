# coin_change_dp.py
# Part 2: Bottom-Up Dynamic Programming (Coin Denomination) for Zero-Waste Eco-Crate Packing
# BAXU2113 Algorithm Analysis | Track A (UN SDG 12)


def pack_crates_dp(total_weight_kg, crate_sizes=None):
  """
  Finds the minimum number of reusable eco-crates needed to pack the rescued
  food weight with zero wasted space using Bottom-Up Dynamic Programming.

  Args:
      total_weight_kg (int): Total rescued food weight from job_sequencing.py.
      crate_sizes (list[int]): Available crate capacities in kg (default: [1, 3, 4]).

  Returns:
      dict: Optimal DP crate plan, Greedy baseline comparison, and crates saved.
  """
  # Use default crate sizes [1, 3, 4] kg if none are provided
  if crate_sizes is None:
    crate_sizes = [1, 3, 4]

  # Input validation to reject negative weights or invalid crate sizes
  if total_weight_kg < 0:
    raise ValueError("Total weight cannot be negative.")
  if not crate_sizes or any(c <= 0 for c in crate_sizes):
    raise ValueError("Crate sizes must be positive integers.")

  # Edge case: 0 kg of food requires 0 eco-crates
  if total_weight_kg == 0:
    return {
        "possible": True,
        "min_crates": 0,
        "dp_crates": [],
        "greedy_crates": [],
        "crates_saved": 0,
    }

  # 1. Initialize Bottom-Up DP table and backtracking tracker
  # dp[w] stores the minimum crates needed for weight w; Time: O(k * W), Space: O(W)
  dp = [float("inf")] * (total_weight_kg + 1)
  dp[0] = 0
  last_crate = [-1] * (total_weight_kg + 1)

  # 2. Solve subproblems from 1 kg up to total_weight_kg
  # Recurrence: dp[w] = min(dp[w - crate] + 1) for all crate <= w
  for w in range(1, total_weight_kg + 1):
    for crate in crate_sizes:
      if crate <= w and dp[w - crate] + 1 < dp[w]:
        dp[w] = dp[w - crate] + 1
        last_crate[w] = crate

  # Return infeasible status if exact zero-waste packing cannot be formed
  if dp[total_weight_kg] == float("inf"):
    return {
        "possible": False,
        "min_crates": -1,
        "dp_crates": [],
        "greedy_crates": [],
        "crates_saved": 0,
    }

  # 3. Backtrack through last_crate[] to reconstruct the exact crate list
  dp_crates = []
  curr = total_weight_kg
  while curr > 0:
    crate = last_crate[curr]
    dp_crates.append(crate)
    curr -= crate
  dp_crates.sort(reverse=True)

  # 4. Compare against Greedy baseline (largest crate first) to measure SDG 12 savings
  greedy_crates = _pack_crates_greedy(total_weight_kg, crate_sizes)
  crates_saved = (
      (len(greedy_crates) - len(dp_crates)) if greedy_crates else 0
  )

  return {
      "possible": True,
      "min_crates": int(dp[total_weight_kg]),
      "dp_crates": dp_crates,
      "greedy_crates": greedy_crates,
      "crates_saved": max(0, crates_saved),
  }


def _pack_crates_greedy(total_weight_kg, crate_sizes):
  """Greedy baseline helper: repeatedly picks the largest crate that fits."""
  remaining = total_weight_kg
  chosen = []
  for crate in sorted(crate_sizes, reverse=True):
    while remaining >= crate:
      chosen.append(crate)
      remaining -= crate
  return chosen if remaining == 0 else []


def print_packing_plan(total_weight_kg, crate_sizes, result):
  """Prints the DP vs. Greedy eco-crate packing results."""
  print("\n=== ZERO-WASTE ECO-CRATE PACKING (COIN DENOMINATION DP) ===")
  print(f"Target Rescued Weight : {total_weight_kg} kg")
  print(f"Available Eco-Crates  : {crate_sizes} kg")
  print("-" * 65)

  if not result["possible"]:
    print("Status: Exact zero-waste packing is not possible with these crates.")
    return

  print(
      f"DP Optimal Packing    : {result['min_crates']} crate(s) ->"
      f" {result['dp_crates']}"
  )
  if result["greedy_crates"]:
    print(
        f"Greedy Baseline       : {len(result['greedy_crates'])} crate(s) ->"
        f" {result['greedy_crates']}"
    )
    if result["crates_saved"] > 0:
      print(
          f"SDG 12 Packaging Saved: {result['crates_saved']} fewer crate(s) used"
          " via DP!"
      )
  print("-" * 65)


# Standalone test block (skipped when imported by main.py or benchmark.py)
if __name__ == "__main__":
  crates = [1, 3, 4]

  # Test 1: Counter-example where DP beats Greedy (6 kg -> [3, 3] vs [4, 1, 1])
  res_demo = pack_crates_dp(6, crates)
  print_packing_plan(6, crates, res_demo)

  # Test 2: Rescued food weight from Part 1 (15 kg -> [4, 4, 4, 3])
  res_member1 = pack_crates_dp(15, crates)
  print_packing_plan(15, crates, res_member1)
