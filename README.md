# DengueSignal

BAXU2113 Algorithm Analysis, Track A. SDG 3: Good Health and Well-being.

- Greedy algorithm: Huffman coding (`huffman.py`)
- Dynamic programming: Binomial Coefficient (`binomial.py`)

## Run it (Python 3)

```
python main.py                                          # menu
python main.py demo                                     # full demo
python main.py plan --need 8 --arrive 0.8 --confidence 0.95
python -m unittest -v                                   # 9 tests
```

Only the timing charts need an extra package:

```
pip install -r requirements.txt
python benchmark.py                                     # overwrites the timing files in results/
```

## Files

- `trap_data.py` makes the trap readings. They are SIMULATED, not field data.
- `data/` holds the two sample weeks. Week 1 teaches the codes, week 2 is compressed.
- `results/` holds the timing CSV files, charts and saved program output used in the report.
