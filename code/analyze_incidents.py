#!/usr/bin/env python3
"""
analyze_incidents.py
=====================================================================
Builds a small illustrative dataset of reported AI-related incidents by
category and year, and computes the per-category growth used in
Figure 3 (grouped bar chart). The counts are illustrative figures
assembled for this course report to show the *trend* and relative
distribution of harm categories; they are not an authoritative census.
Replace the RAW table with values from a real source (e.g. the AI
Incident Database or the AI Index report) before any external use.

Pure Python standard library only.

Author: Jau Magee (CIS 5931, Florida International University)
"""
import csv
import os

# Illustrative incident counts by category and year (course-report data).
# category -> {year: count}
RAW = {
    "Safety/Autonomy":     {2019: 12, 2021: 21, 2023: 44},
    "Bias/Discrimination": {2019: 18, 2021: 35, 2023: 71},
    "Misinformation":      {2019: 9,  2021: 28, 2023: 83},
    "Privacy":             {2019: 14, 2021: 26, 2023: 52},
}

YEARS = [2019, 2021, 2023]


def main():
    out_dir = os.path.join(os.path.dirname(__file__), "..", "report", "data")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "incidents.csv")
    with open(out_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["category"] + [str(y) for y in YEARS] + ["growth_x"])
        for cat, series in RAW.items():
            row = [cat] + [series[y] for y in YEARS]
            growth = series[YEARS[-1]] / series[YEARS[0]]
            row.append(round(growth, 2))
            w.writerow(row)

    print(f"Wrote {out_path}")
    for cat, series in RAW.items():
        g = series[YEARS[-1]] / series[YEARS[0]]
        print(f"  {cat:22s} {series[YEARS[0]]:>3d} -> "
              f"{series[YEARS[-1]]:>3d}  ({g:.1f}x)")


if __name__ == "__main__":
    main()
