"""Run:  python -m unittest -v"""
import math
import random
import unittest

import binomial
import huffman


class HuffmanTests(unittest.TestCase):
    def round_trip(self, readings):
        codes = huffman.build_codes(huffman.build_tree(huffman.count_symbols(readings)))
        data = huffman.to_bytes(huffman.encode(readings, codes))
        self.assertEqual(huffman.decode(huffman.to_bits(data), codes, len(readings)), readings)
        return codes

    def test_round_trip_random(self):
        rng = random.Random(0)
        for _ in range(200):
            self.round_trip([min(15, int(rng.expovariate(0.7))) for _ in range(rng.randint(1, 300))])

    def test_one_symbol_only(self):
        self.assertEqual(self.round_trip([0, 0, 0]), {0: "0"})

    def test_known_average_length(self):
        counts = {"Zero": 70, "Low": 15, "Medium": 10, "High": 5}
        codes = huffman.build_codes(huffman.build_tree(counts))
        self.assertAlmostEqual(sum(counts[s] * len(codes[s]) for s in counts) / 100, 1.45)

    def test_prefix_free(self):
        codes = list(self.round_trip([random.Random(1).randint(0, 15) for _ in range(50)] + list(range(16))).values())
        self.assertFalse(any(a != b and b.startswith(a) for a in codes for b in codes))

    def test_empty_and_cut_message(self):
        with self.assertRaises(ValueError):
            huffman.build_tree({})
        with self.assertRaises(ValueError):
            huffman.decode("0", {1: "00", 2: "1", 3: "01"}, 1)


class BinomialTests(unittest.TestCase):
    def test_against_python(self):
        table = binomial.binomial_table(60, 30)
        for n in range(61):
            for k in range(min(n, 30) + 1):
                self.assertEqual(table[n][k], math.comb(n, k))
                self.assertEqual(binomial.binomial_one_row(n, k), math.comb(n, k))

    def test_recursive_matches(self):
        self.assertEqual(binomial.binomial_recursive(12, 5), 792)

    def test_plan(self):
        traps, chance, history = binomial.plan_traps(8, 0.8, 0.95)
        self.assertEqual(traps, 13)
        self.assertAlmostEqual(chance, 0.969965, places=5)
        self.assertLess(history[-2][1], 0.95)          # 12 traps is not enough

    def test_bad_input(self):
        for bad in [(0, .8, .95), (8, 0, .95), (8, .8, 1)]:
            with self.assertRaises(ValueError):
                binomial.plan_traps(*bad)


if __name__ == "__main__":
    unittest.main()
