# Draw the graph: 17 traps without Huffman, 13 traps with Huffman
# Run: py draw_trap_plan.py
from pathlib import Path

import matplotlib.pyplot as plt

from binomial import binomial_table, chance_enough_reports

# reports needed each week
NEED = 8    
# confidence wanted (%)      
TARGET = 95       
OUTPUT = Path(__file__).parent / "results" / "trap_plan.png"
# try 8 to 20 traps
traps = list(range(8, 21))  
# fill the DP table once            
table = binomial_table(20, NEED)        

# chance (%) of getting enough reports, for every number of traps
def get_chances(arrive):
    chances = []
    for n in traps:
        chances.append(100 * chance_enough_reports(table, n, NEED, arrive))
    return chances

# draw one line and mark the first point that reaches the target
def draw_line(arrive, label, colour, marker):
    chances = get_chances(arrive)
    plt.plot(traps, chances, marker=marker, color=colour, label=label)
    for n, chance in zip(traps, chances):
        if chance >= TARGET:
            plt.plot(n, chance, marker=marker, color=colour, markersize=13)
            plt.text(n, chance - 13, f"{n} traps", ha="center", fontweight="bold")
            print(f"{label}: {n} traps -> {chance:.1f}%")
            break

plt.figure(figsize=(7, 4))
draw_line(0.80, "With Huffman (1 packet, 80%)", "#257de0", "o")
draw_line(0.80 * 0.80, "Without Huffman (2 packets, 64%)", "#c2410c", "s")
plt.axhline(TARGET, linestyle="--", color="grey")
plt.text(8, TARGET + 1.5, "95% target", color="dimgrey")
plt.xlabel("Traps installed")
plt.ylabel("Chance that 8+ reports arrive (%)")
plt.xticks(traps)
plt.ylim(0, 105)
plt.grid(alpha=0.3)
plt.legend(loc="lower right")
plt.tight_layout()
OUTPUT.parent.mkdir(exist_ok=True)
plt.savefig(OUTPUT, dpi=200)
print("Saved:", OUTPUT.name)
plt.show()