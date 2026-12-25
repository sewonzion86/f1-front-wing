"""Compare finished runs with the values of the report:  python scripts/compare.py runs/fine1 [runs/fine2 ...]"""
import csv
import json
import sys
from pathlib import Path

TABLE = Path(__file__).resolve().parent.parent / "results" / "forces.csv"
LIMIT = 5.0                                          # percent. The mesh depends on the version of gmsh.


def main(runs):
    reported = {r["elements"]: r for r in csv.DictReader(open(TABLE))}
    bad = 0
    print(f"{'wing':16s}{'quantity':18s}{'report':>9s}{'this run':>10s}{'difference':>12s}")
    for run in runs:
        new, old = json.load(open(f"{run}/forces.json")), reported[run.rstrip('/')[-1]]
        for key in ("downforce_N", "pressure_drag_N"):
            d = 100 * (new[key] / float(old[key]) - 1)
            bad += abs(d) > LIMIT
            print(f"{old['elements'] + ' element(s)':16s}{key:18s}{float(old[key]):9.1f}{new[key]:10.1f}{d:+11.1f}%")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1:]) else 0)
