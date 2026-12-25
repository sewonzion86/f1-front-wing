import glob
import json
import sys

import numpy as np
import pyvista as pv

RHO, SPEED, AREA = 1.225, 50.0, 0.25 * 0.5


def last_vtk(run):
    folders = [f for f in glob.glob(f"{run}/VTK/*_*") if f.rsplit("_", 1)[-1].isdigit()]
    return max(folders, key=lambda f: int(f.rsplit("_", 1)[-1]))


def pressure_force(surface):
    s = surface.triangulate()
    a, b, c = (np.asarray(s.points, float)[s.faces.reshape(-1, 4)[:, i]] for i in (1, 2, 3))
    return (RHO * np.asarray(s.cell_data["p"], float)[:, None] * 0.5 * np.cross(b - a, c - a)).sum(0)


def forces(run):
    folder = last_vtk(run)
    drag, up, side = pressure_force(pv.read(f"{folder}/boundary/wing.vtp"))
    q = 0.5 * RHO * SPEED ** 2 * AREA
    return {"iteration": int(folder.rsplit("_", 1)[-1]), "downforce_N": -up, "pressure_drag_N": drag, "side_force_N": side,
            "CL": -up / q, "CD": drag / q, "L_over_D": -up / drag}


if __name__ == "__main__":
    for run in sys.argv[1:]:
        result = forces(run)
        json.dump(result, open(f"{run}/forces.json", "w"), indent=1)
        print(run, "  ".join(f"{k} {v:.4g}" for k, v in result.items()))
