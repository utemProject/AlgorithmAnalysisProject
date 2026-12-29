# Low-Data Mosquito Trap Alerts (SDG 3)

Run on Windows:

    py main.py          menu
    py main.py demo     full demo
    py -m unittest test_algorithms
    py benchmark.py     timing charts (needs matplotlib)

## Data (real)

Encarnação, J. (2026). Smart-trap hourly detections of female Aedes mosquitoes,
Barcelona, 2020-2026 (Version v1) [Data set]. Zenodo.
https://doi.org/10.5281/zenodo.24568716 - licence CC BY 4.0

- data/week1_training.csv: 22 to 28 July 2024, traps ASPB 1 to ASPB 5
- data/week2_to_send.csv: 29 July to 4 August 2024, same traps

Changes made: two weeks and five traps were selected and the columns were renamed.
To make both files again, put smart_trap_hourly.csv in data/ and run: py trap_data.py
benchmark.py uses generated inputs only to measure speed.

Timing results in results/ were measured on Windows 11, Intel Core i7-1195G7,
16 GB RAM, Python 3.14.3. Running benchmark.py again replaces them, and the
times will change a little on every run.
