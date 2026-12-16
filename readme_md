# Task 1: Virtual Sensor Interface Specification

This folder contains the interface specification and Python validation script for the simulated sensor monitor task.

## Files Included
* `practice-data.csv` – Original 24-row dataset provided for the task.
* `interface_spec.md` – Defines the CSV schema, sensor units (`V`, `A`, `°C`), valid ranges, and error codes.
* `synthetic-edge-cases.csv` – 6 fake test rows I added to test out-of-range numbers and broken formatting (since `practice-data.csv` has no errors).
* `validate.py` – Python script that checks both CSV files against the spec.

## How to Run
Requires Python 3.8+ (uses built-in libraries only, no `pip install` needed).

1. Make sure `validate.py`, `practice-data.csv`, and `synthetic-edge-cases.csv` are in the same folder.
2. Run:
   ```bash
   python validate.py