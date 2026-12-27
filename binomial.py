"""Option 2 - Dynamic programming: Binomial Coefficient.

Recurrence:  C(n, k) = C(n-1, k-1) + C(n-1, k),   C(n, 0) = C(n, n) = 1
Each answer is stored in a table, so nothing is calculated twice.
"""


def binomial_table(n, k):
    """Bottom-up DP table. table[i][j] = C(i, j). Time O(nk), space O(nk)."""
    table = [[0] * (k + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(min(i, k) + 1):
            if j == 0 or j == i:
                table[i][j] = 1
            else:
                table[i][j] = table[i - 1][j - 1] + table[i - 1][j]
    return table


def binomial_one_row(n, k):
    """Same recurrence, but keeps one row only. Time O(nk), space O(k)."""
    row = [1] + [0] * k
    for i in range(1, n + 1):
        for j in range(min(i, k), 0, -1):          # right to left keeps old values safe
            row[j] += row[j - 1]
    return row[k]


def binomial_recursive(n, k):
    """No table: repeats the same work many times. For comparison only."""
    if k == 0 or k == n:
        return 1
    return binomial_recursive(n - 1, k - 1) + binomial_recursive(n - 1, k)


def chance_enough_reports(table, n, need, arrive):
    """Chance that at least `need` of `n` reports arrive.

    = 1 - (chance that 0, 1, ..., need-1 reports arrive)
    """
    too_few = 0.0
    for i in range(need):
        too_few += table[n][i] * arrive ** i * (1 - arrive) ** (n - i)
    return 1 - too_few


def plan_traps(need, arrive, confidence, max_traps=200):
    """Smallest number of traps that reaches the wanted confidence.

    Returns (traps, chance, history). traps is None if max_traps is not enough.
    """
    if not 1 <= need <= max_traps <= 1000:
        raise ValueError("Need 1 <= need <= max_traps <= 1000")
    if not 0 < arrive <= 1 or not 0 < confidence < 1:
        raise ValueError("arrive must be in (0, 1] and confidence in (0, 1)")
    table = binomial_table(max_traps, need)
    history = []
    for n in range(need, max_traps + 1):
        chance = chance_enough_reports(table, n, need, arrive)
        history.append((n, chance))
        if chance >= confidence:
            return n, chance, history
    return None, history[-1][1], history
