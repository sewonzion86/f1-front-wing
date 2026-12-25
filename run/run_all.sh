#!/bin/bash
# All three wings of the report. Set NP to the number of cores.
set -e
cd "$(dirname "$(readlink -f "$0")")/.."
for c in 1 2 3; do ./run/run_wing.sh $c fine; done
python3 scripts/compare.py runs/fine1 runs/fine2 runs/fine3
