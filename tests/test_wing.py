import csv
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
ROWS = list(csv.DictReader(open(ROOT / "results" / "forces.csv")))
DOMAIN = 2.8 * 0.9 * 0.8


@pytest.fixture(scope="module", params=[1, 2, 3])
def mesh(request, tmp_path_factory):
    out = tmp_path_factory.mktemp("mesh") / "wing.msh"
    subprocess.run([sys.executable, ROOT / "scripts" / "make_mesh.py", str(request.param), str(out), "0.03"], check=True, capture_output=True)
    lines = out.read_text().splitlines()
    i = lines.index("$PhysicalNames")
    names = {int(l.split()[1]): l.split()[2].strip('"') for l in lines[i + 2:i + 2 + int(lines[i + 1])]}
    i = lines.index("$Nodes")
    nodes = np.array([l.split()[1:] for l in lines[i + 2:i + 2 + int(lines[i + 1])]], float)
    i = lines.index("$Elements")
    tris, tets = {}, []
    for l in lines[i + 2:i + 2 + int(lines[i + 1])]:
        e = [int(x) for x in l.split()]
        if e[1] == 2:
            tris.setdefault(names[e[3]], []).append(e[-3:])
        elif e[1] == 4:
            tets.append(e[-4:])
    return request.param, nodes, {k: np.array(v) - 1 for k, v in tris.items()}, np.array(tets) - 1


def test_all_patches_exist(mesh):
    assert set(mesh[2]) == {"inlet", "outlet", "ground", "top", "symm", "side", "wing"}


def test_cells_fill_the_domain_around_the_wing(mesh):
    elements, nodes, _, tets = mesh
    a, b, c, d = (nodes[tets[:, i]] for i in range(4))
    cells = np.abs(np.einsum("ij,ij->i", b - a, np.cross(c - a, d - a))).sum() / 6
    wing = 1000 * (DOMAIN - cells)
    assert 2.0 < wing < 4.0


def test_wing_clears_the_ground(mesh):
    _, nodes, tris, _ = mesh
    p = nodes[np.unique(tris["wing"])]
    assert p[:, 1].min() == pytest.approx(0.025, abs=1e-6)
    assert p[p[:, 2] < 0.45][:, 1].min() == pytest.approx(0.062, abs=0.002)


def test_table_is_consistent():
    q = 0.5 * 1.225 * 50 ** 2 * 0.25 * 0.5
    for r in ROWS:
        assert float(r["downforce_N"]) / q == pytest.approx(float(r["CL"]), abs=0.01)
        assert float(r["pressure_drag_N"]) / q == pytest.approx(float(r["CD"]), abs=0.001)
        assert float(r["downforce_N"]) / float(r["pressure_drag_N"]) == pytest.approx(float(r["L_over_D"]), abs=0.15)


@pytest.mark.parametrize("elements", [1, 2, 3])
def test_cad_opens_at_true_size(elements):
    text = next((ROOT / "cad").glob(f"front-wing-{elements}-*.step")).read_text()
    assert "SI_UNIT(.MILLI.,.METRE.)" in text
    number = r"\s*([-+0-9.E]+)\s*"
    points = np.array(re.findall(rf"CARTESIAN_POINT\s*\('',\s*\({number},{number},{number}\)", text), float)
    assert points[:, 2].max() == pytest.approx(506, abs=0.1)
    assert np.ptp(points[:, 1]) == pytest.approx(170, abs=1)
