#!/bin/bash
# One wing from geometry to forces:   ./run/run_wing.sh <1|2|3 elements> [fine|coarse]
# fine:   4 mm cells, about one million tetrahedra, 250 iterations upwind, then second order up to iteration 800 (the report)
# coarse: 6 mm cells and 30 iterations, only to test the installation
set -e
source "${FOAM_BASHRC:-/usr/share/openfoam/etc/bashrc}" > /dev/null 2>&1 || true
ROOT="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
cd "$ROOT"
NP=${NP:-2}
CFG=${1:?number of elements: 1, 2 or 3}
MODE=${2:-fine}
if [ "$MODE" = fine ]; then HMIN=0.004; else HMIN=0.006; fi
D=runs/$MODE$CFG
rm -rf "$D"; mkdir -p "$D"
python3 scripts/make_mesh.py "$CFG" "$D/mesh.msh" $HMIN > "$D/log.gen" 2>&1
cp -r case/. "$D/"
gmshToFoam "$D/mesh.msh" -case "$D" > "$D/log.gmsh" 2>&1
python3 scripts/boundary_conditions.py "$D"
checkMesh -case "$D" > "$D/log.check" 2>&1
printf 'FoamFile{version 2.0;format ascii;class dictionary;object decomposeParDict;}\nnumberOfSubdomains %s;method simple;simpleCoeffs{n (%s 1 1);delta 0.001;}\n' "$NP" "$NP" > "$D/system/decomposeParDict"
solve() { mpirun --allow-run-as-root -np "$NP" simpleFoam -parallel -case "$D" > "$D/$1" 2>&1; }
if [ "$MODE" = fine ]; then
  sed -i 's/endTime 30/endTime 250/; s/writeInterval 700/writeInterval 250/' "$D/system/controlDict"
  decomposePar -case "$D" > "$D/log.decomp" 2>&1
  solve log.upwind
  sed -i 's/div(phi,U) bounded Gauss upwind/div(phi,U) bounded Gauss linearUpwind grad(U)/' "$D/system/fvSchemes"
  sed -i 's/endTime 250/endTime 800/; s/writeInterval 250/writeInterval 800/; s/startFrom startTime/startFrom latestTime/' "$D/system/controlDict"
  solve log.second_order
else
  decomposePar -case "$D" > "$D/log.decomp" 2>&1
  solve log.upwind
fi
reconstructPar -latestTime -case "$D" > "$D/log.recon" 2>&1
foamToVTK -latestTime -ascii -case "$D" > "$D/log.vtk" 2>&1
python3 scripts/forces.py "$D"
