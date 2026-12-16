"""
Virtual Sensor Interface Validator (Task 1)
Validates sensor CSV files against interface_spec.md using Python standard library only.
"""

import csv
import re
from datetime import datetime
from collections import Counter

SENSOR_SPEC = {
    "voltage": {"unit": "V", "min": 0.0, "max": 100.0},
    "current": {"unit": "A", "min": 0.0, "max": 100.0},
    "temperature": {"unit": "°C", "min": -40.0, "max": 125.0},
}

ALLOWED_STATUSES = {"open", "pending", "closed"}
ID_PATTERN = re.compile(r"^SAMPLE-\d{4}$")


def validate_row(row, seen_ids):
    errors = []
    breach = False

    sample_id = (row.get("sample_id") or "").strip()
    if not ID_PATTERN.match(sample_id) or sample_id in seen_ids:
        errors.append("ERR_ID_FORMAT")
    else:
        seen_ids.add(sample_id)

    ts = (row.get("timestamp") or "").strip()
    try:
        datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        errors.append("ERR_TIMESTAMP")

    sensor = (row.get("sensor") or "").strip()
    if sensor not in SENSOR_SPEC:
        errors.append("ERR_SENSOR_ENUM")

    val_raw = (row.get("value") or "").strip()
    thr_raw = (row.get("threshold") or "").strip()
    val, thr = None, None
    try:
        val = float(val_raw)
        thr = float(thr_raw)
    except ValueError:
        errors.append("ERR_VALUE_TYPE")

    if sensor in SENSOR_SPEC and val is not None and thr is not None:
        spec = SENSOR_SPEC[sensor]
        if not (spec["min"] <= val <= spec["max"]) or not (spec["min"] <= thr <= spec["max"]):
            errors.append("ERR_OUT_OF_RANGE")
        elif val > thr:
            breach = True

    status = (row.get("status") or "").strip()
    if status not in ALLOWED_STATUSES:
        errors.append("ERR_STATUS_ENUM")

    return errors, breach


def run_validation(filepath, filter_category=None):
    seen_ids = set()
    total = 0
    valid = 0
    invalid = 0
    breaches = Counter()
    error_details = []

    with open(filepath, mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if filter_category and row.get("test_category") != filter_category:
                continue
            total += 1
            errors, breach = validate_row(row, seen_ids)
            if errors:
                invalid += 1
                error_details.append((row.get("sample_id", "N/A"), errors))
            else:
                valid += 1
                if breach:
                    breaches[row["sensor"]] += 1

    return {
        "total": total,
        "valid": valid,
        "invalid": invalid,
        "breaches": dict(breaches),
        "total_breaches": sum(breaches.values()),
        "error_details": error_details,
    }


def main():
    print("=" * 65)
    print("VIRTUAL SENSOR INTERFACE VALIDATION REPORT")
    print("=" * 65)

    # Case 1: Nominal Happy Path (practice-data.csv)
    c1 = run_validation("practice-data.csv")
    c1_pass = (c1["total"] == 24 and c1["valid"] == 24 and c1["invalid"] == 0)
    print(f"\n[CASE 1] Nominal Dataset Validation (practice-data.csv)")
    print(f"  Expected : 24/24 valid rows, 0 errors")
    print(f"  Observed : {c1['valid']}/{c1['total']} valid rows, {c1['invalid']} errors")
    print(f"  Result   : {'PASS' if c1_pass else 'FAIL'}")

    # Case 2: Synthetic Out-of-Range / Unit Violation
    c2 = run_validation("synthetic-edge-cases.csv", filter_category="out_of_range")
    c2_pass = (c2["total"] == 3 and c2["invalid"] == 3)
    print(f"\n[CASE 2] Out-of-Range / Unit Violations (synthetic-edge-cases.csv)")
    print(f"  Expected : 3/3 rows rejected with ERR_OUT_OF_RANGE")
    print(f"  Observed : {c2['invalid']}/{c2['total']} rows rejected -> {c2['error_details']}")
    print(f"  Result   : {'PASS' if c2_pass else 'FAIL'}")

    # Case 3: Synthetic Schema / Type / Enum Violations
    c3 = run_validation("synthetic-edge-cases.csv", filter_category="schema_error")
    c3_pass = (c3["total"] == 3 and c3["invalid"] == 3)
    print(f"\n[CASE 3] Schema & Data Type Violations (synthetic-edge-cases.csv)")
    print(f"  Expected : 3/3 rows rejected with schema/type error codes")
    print(f"  Observed : {c3['invalid']}/{c3['total']} rows rejected -> {c3['error_details']}")
    print(f"  Result   : {'PASS' if c3_pass else 'FAIL'}")

    # Case 4: Threshold Breach Detection (practice-data.csv)
    c4_pass = (c1["total_breaches"] == 13)
    print(f"\n[CASE 4] Threshold Breach Detection (value > threshold)")
    print(f"  Expected : 13 total breaches (temperature: 6, voltage: 4, current: 3)")
    print(f"  Observed : {c1['total_breaches']} total breaches {c1['breaches']}")
    print(f"  Result   : {'PASS' if c4_pass else 'FAIL'}")

    print("\n" + "=" * 65)
    all_passed = all([c1_pass, c2_pass, c3_pass, c4_pass])
    print(f"OVERALL STATUS: {'ALL 4 VALIDATION CASES PASSED' if all_passed else 'SOME CASES FAILED'}")
    print("=" * 65)


if __name__ == "__main__":
    main()