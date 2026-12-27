"""DengueSignal - low-data mosquito trap alerts (SDG 3).

Run:  python main.py            menu
      python main.py demo       full demo with the sample data
      python main.py plan --need 8 --arrive 0.8 --confidence 0.95
"""
import argparse
import math
import random
from pathlib import Path

import huffman
from binomial import plan_traps
from trap_data import MAX_COUNT, load_csv, make_week, save_csv

HERE = Path(__file__).parent
OLD_WEEK, NEW_WEEK = HERE / "data" / "week1_training.csv", HERE / "data" / "week2_to_send.csv"
FIXED_BITS = 4            # 0-15 fits in 4 bits without compression
PACKET_BYTES = 51         # assumed payload limit of one long-range LoRaWAN packet
NEED, ARRIVE, CONFIDENCE = 8, 0.80, 0.95     # assumptions for the demo


def prepare_data():
    if not OLD_WEEK.exists():
        OLD_WEEK.parent.mkdir(exist_ok=True)
        save_csv(make_week(13, seed=1), OLD_WEEK)
        save_csv(make_week(13, seed=2), NEW_WEEK)
    return load_csv(OLD_WEEK), load_csv(NEW_WEEK)


def make_codebook(old_week):
    """Learn the codes from last week's data. All traps store the same codebook."""
    counts = huffman.count_symbols([c for readings in old_week.values() for c in readings])
    for symbol in range(MAX_COUNT + 1):            # +1 so unseen counts still get a code
        counts[symbol] = counts.get(symbol, 0) + 1
    return counts, huffman.build_codes(huffman.build_tree(counts))


def packets(size):
    return math.ceil(size / PACKET_BYTES)


def send_reports(show=True):
    """Compress, send and decode one weekly report per trap."""
    old_week, new_week = prepare_data()
    counts, codes = make_codebook(old_week)
    if show:
        print("\nSTEP 1  Huffman codebook (learned from week 1)")
        print("count  seen  code")
        for symbol in sorted(codes, key=lambda s: (len(codes[s]), s)):
            print(f"{symbol:>5} {counts[symbol]:>5}  {codes[symbol]}")
        print("\nSTEP 2  Compress the week 2 reports")
        print("trap     fixed  Huffman  saved  packets  decoded OK")
    rows = []
    for trap, readings in new_week.items():
        fixed = math.ceil(len(readings) * FIXED_BITS / 8)
        message = huffman.to_bytes(huffman.encode(readings, codes))
        ok = huffman.decode(huffman.to_bits(message), codes, len(readings)) == readings
        rows.append((trap, fixed, len(message), ok, sum(readings)))
        if show:
            print(f"{trap}  {fixed:>3} B  {len(message):>4} B  {1 - len(message) / fixed:>5.1%}"
                  f"  {packets(fixed)} -> {packets(len(message))}   {ok}")
    total_fixed, total_new = sum(r[1] for r in rows), sum(r[2] for r in rows)
    if show:
        print(f"TOTAL   {total_fixed:>4} B  {total_new:>4} B  {1 - total_new / total_fixed:>5.1%}")
    return rows


def show_plan(need, arrive, confidence, label=""):
    traps, chance, history = plan_traps(need, arrive, confidence)
    print(f"\n{label}Need {need} reports, each arrives {arrive:.0%} of the time, target {confidence:.0%}")
    for n, value in history[-6:]:
        print(f"  {n:>3} traps -> {value:6.1%}" + ("  <-- enough" if n == traps else ""))
    if traps is None:
        print("  Not reachable with 200 traps")
    return traps, chance


def simulate(traps, need, arrive, weeks=1_000_000, seed=3):
    """Check the DP answer by rolling dice for many pretend weeks."""
    rng = random.Random(seed)
    good = sum(sum(rng.random() < arrive for _ in range(traps)) >= need for _ in range(weeks))
    return good / weeks


def demo():
    rows = send_reports()
    before, after = max(packets(r[1]) for r in rows), max(packets(r[2]) for r in rows)
    print("\nSTEP 3  Binomial DP: how many traps should we install?")
    a, _ = show_plan(NEED, ARRIVE ** before, CONFIDENCE, f"[Without Huffman, {before} packets] ")
    b, chance = show_plan(NEED, ARRIVE ** after, CONFIDENCE, f"[With Huffman, {after} packet(s)] ")
    print(f"\nResult: Huffman cuts the plan from {a} traps to {b} traps.")
    print(f"Check: DP says {chance:.2%}, simulation of 1,000,000 weeks says "
          f"{simulate(b, NEED, ARRIVE ** after):.2%}")
    print("\nSTEP 4  Health office view: check these places first")
    for trap, _, _, _, total in sorted(rows, key=lambda r: -r[4])[:3]:
        print(f"  {trap}: {total} mosquitoes this week")


def ask(text, kind, default):
    answer = input(f"{text} [{default}]: ").strip()
    return kind(answer) if answer else default


def menu():
    while True:
        print("\n=== DengueSignal ===\n1. Compress and send weekly reports\n"
              "2. Plan how many traps to install\n3. Full demo\n4. Quit")
        choice = input("Choose 1-4: ").strip()
        try:
            if choice == "1":
                send_reports()
            elif choice == "2":
                show_plan(ask("Reports needed", int, NEED), ask("Chance each arrives (0-1)", float, ARRIVE),
                          ask("Confidence wanted (0-1)", float, CONFIDENCE))
            elif choice == "3":
                demo()
            elif choice == "4":
                return
            else:
                print("Please type 1, 2, 3 or 4")
        except ValueError as error:
            print("Input problem:", error)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DengueSignal")
    parser.add_argument("mode", nargs="?", default="menu", choices=["menu", "demo", "plan"])
    parser.add_argument("--need", type=int, default=NEED)
    parser.add_argument("--arrive", type=float, default=ARRIVE)
    parser.add_argument("--confidence", type=float, default=CONFIDENCE)
    args = parser.parse_args()
    if args.mode == "demo":
        demo()
    elif args.mode == "plan":
        show_plan(args.need, args.arrive, args.confidence)
    else:
        menu()
