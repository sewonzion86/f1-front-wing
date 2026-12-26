# Front wing close to the ground

[![tests](https://github.com/sewonzion86/f1-front-wing/actions/workflows/tests.yml/badge.svg)](https://github.com/sewonzion86/f1-front-wing/actions/workflows/tests.yml)
[![OpenFOAM v1912](https://github.com/sewonzion86/f1-front-wing/actions/workflows/openfoam.yml/badge.svg)](https://github.com/sewonzion86/f1-front-wing/actions/workflows/openfoam.yml)

A Formula 1 front wing flies upside down, a few centimetres above the road, and uses several elements to press the car down. How much does each extra element add, and what does it cost? I built a simple wing with an endplate and calculated the flow for one, two and three elements at 50 m/s.

![Air speed in the middle of the wing with one, two and three elements](images/speed_mid_plane.jpg)

*Air speed in m/s, halfway along the wing. The air races through the gap between wing and road, and every flap speeds it up further.*

## Results

![Downforce, drag and their ratio](images/forces.png)

The first flap triples the downforce. The second adds another 272 N, but it brings more than twice as much extra drag as the first one did. The wing with one element is the most efficient, and the wing with three pushes the car down almost five times harder.

The three wings also run on GitHub, from the drawing to the forces, in 13 to 19 minutes each. They give 170.8, 551.0 and 823.2 N of downforce against 171, 551 and 823 N in the report, and the drag agrees within 0.5%.

| Pressure around the wing | Pressure on the road under it |
|---|---|
| ![Pressure in the middle of the wing](images/pressure_mid_plane.jpg) | ![Pressure on the ground](images/pressure_on_the_ground.jpg) |

Behind three elements, the air no longer follows the wing everywhere. A slow, swirling region forms next to the endplate:

![Air speed and rotation behind the wing with three elements](images/vortices_three_elements.jpg)

## The set-up

![CAD models of the wing with one, two and three elements](images/cad.png)

*The three wings as CAD solids. The calculation covers half a wing and mirrors it at the open end.*

| | |
|---|---|
| Wing | half a wing, 0.5 m long, with an endplate; main element 250 mm deep, flaps of 120 mm at 14° and 90 mm at 28° |
| Height above the road | 62 mm at the lowest point; the road moves with the air |
| Mesh | 0.9 to 1.1 million tetrahedra from gmsh 4.15, 4 mm at the wing |
| Solver | OpenFOAM v1912, `simpleFoam`, k-ω SST, 800 iterations |

## Run it

You need OpenFOAM v1912 (`sudo apt install openfoam` on Ubuntu) and Python.

```bash
pip install -r requirements.txt
./run/run_wing.sh 2 coarse
NP=4 ./run/run_wing.sh 2 fine
python -m pytest -q
```

`2` is the number of elements. `coarse` only tests the installation, `fine` is the calculation of the report, here on four cores. The last line checks geometry and results without OpenFOAM.

| Path | Content |
|---|---|
| `cad/` | The three wings as STEP files in millimetres, for SolidWorks or Fluent |
| `scripts/export_step.py` | Writes these STEP files |
| `scripts/make_mesh.py` | Wing geometry and mesh |
| `case/`, `scripts/boundary_conditions.py` | OpenFOAM settings and boundary conditions |
| `scripts/forces.py`, `scripts/compare.py` | Forces from the pressure on the wing, and the comparison with the report |
| `results/forces.csv` | Results of the report |
| `reports/front-wing-cfd-report.pdf` | The full report |

## Limits

- A generic wing, not a copy of any team's design.
- The forces come from pressure only, without friction. The mesh has no layers along the walls, and there was no mesh study.
- The run with three elements settled least well, because part of its flow is separated. It is also sensitive to the mesh: with the mesh that gmsh 5.0 makes, the solution blew up after 40 iterations. That is why `requirements.txt` fixes the version.
- There is no wind-tunnel data for this shape. Use the results to compare the three wings with each other.

---

Sewon Zion S, B.E. Aeronautical Engineering. More projects: [github.com/sewonzion86](https://github.com/sewonzion86)
