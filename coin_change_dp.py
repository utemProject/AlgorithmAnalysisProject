# coin_change_dp.py
# Part 2: Dynamic Programming (Coin Denomination) for Zero-Waste Eco-Crate Packing (SDG 12)



def pack_crates_dp(total_weight_kg, crate_sizes=None):
  """
    Calculates the minimum number of reusable eco-crates needed to pack the
    rescued food weight with zero wasted space using Bottom-Up DP.

    Args:
        total_weight_kg (int): Total rescued food weight from job_sequencing.py
        crate_sizes (list[int]): Available reusable crate capacities in kg (default: [1, 3, 4])

    Returns:
        dict: Standardized output containing:
            possible (bool), min_crates (int), dp_crates (list[int]),
            greedy_crates (list[int]), crates_saved (int)
    """
  if crate_sizes is None:
    crate_sizes = [1, 3, 4]

  if total_weight_kg < 0:
    raise ValueError("Total weight cannot be negative.")
  if not crate_sizes or any(c <= 0 for c in crate_sizes):
    raise ValueError("Crate sizes must be positive integers.")

  # Edge case: 0 kg of food rescued
  if total_weight_kg == 0:
    return {
        "possible": True,
        "min_crates": 0,
        "dp_crates": [],
        "greedy_crates": [],
        "crates_saved": 0,
    }

  # 1. Bottom-Up DP Table: dp[w] = minimum crates needed for weight w
  # Time: O(n * W) | Space: O(W)
  dp = [float("inf")] * (total_weight_kg + 1)
  dp[0] = 0
  last_crate = [-1] * (total_weight_kg + 1)

  for w in range(1, total_weight_kg + 1):
    for crate in crate_sizes:
      if crate <= w and dp[w - crate] + 1 < dp[w]:
        dp[w] = dp[w - crate] + 1
        last_crate[w] = crate

  # If exact zero-waste packing is impossible
  if dp[total_weight_kg] == float("inf"):
    return {
        "possible": False,
        "min_crates": -1,
        "dp_crates": [],
        "greedy_crates": [],
        "crates_saved": 0,
    }

  # 2. Backtrack to reconstruct the optimal crate combination
  dp_crates = []
  curr = total_weight_kg
  while curr > 0:
    crate = last_crate[curr]
    dp_crates.append(crate)
    curr -= crate
  dp_crates.sort(reverse=True)

  # 3. Greedy comparison baseline (always grabs the largest crate first)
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
  """Helper function: Greedy baseline to contrast against optimal DP packing."""
  remaining = total_weight_kg
  chosen = []
  for crate in sorted(crate_sizes, reverse=True):
    while remaining >= crate:
      chosen.append(crate)
      remaining -= crate
  return chosen if remaining == 0 else []


def print_packing_plan(total_weight_kg, crate_sizes, result):
  """Prints a clean summary matching Member 1's output style."""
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


# Standalone test block (won't run when imported by main.py)
if __name__ == "__main__":
  crates = [1, 3, 4]

  # Test 1: Classic proof where DP beats Greedy (6 kg -> DP uses [3, 3] vs Greedy [4, 1, 1])
  res_demo = pack_crates_dp(6, crates)
  print_packing_plan(6, crates, res_demo)

  # Test 2: Exact output weight from Member 1's sample_batches (15 kg)
  res_member1 = pack_crates_dp(15, crates)
  print_packing_plan(15, crates, res_member1)
