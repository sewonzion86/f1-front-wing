"""Draw images/forces.png from results/forces.csv:  python scripts/make_charts.py"""
import csv
import glob
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parent.parent
INK, MUTE, GRID, BLUE, COPPER = "#1B2530", "#5B6670", "#E3E7EB", "#1B5E9B", "#C4561B"
for f in glob.glob("/usr/share/fonts/**/FiraSans-*.ttf", recursive=True):
    font_manager.fontManager.addfont(f)
have = any(f.name == "Fira Sans" for f in font_manager.fontManager.ttflist)
plt.rcParams.update({
    "font.family": ["Fira Sans", "DejaVu Sans"] if have else ["DejaVu Sans"], "font.size": 10, "text.color": INK,
    "axes.labelcolor": INK, "axes.edgecolor": "#AEB7BF", "axes.linewidth": 0.8, "xtick.color": INK, "ytick.color": MUTE,
    "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True, "axes.titlelocation": "left",
    "axes.titlesize": 11, "savefig.dpi": 170})

rows = list(csv.DictReader(open(ROOT / "results" / "forces.csv")))
name = ["1 element", "2 elements", "3 elements"]
fig, ax = plt.subplots(1, 3, figsize=(9.4, 2.7), layout="constrained")
for a, key, title, colour, text in ((ax[0], "downforce_N", "Downforce, half wing (N)", BLUE, "{:.0f}"),
                                    (ax[1], "pressure_drag_N", "Pressure drag, half wing (N)", COPPER, "{:.1f}"),
                                    (ax[2], "L_over_D", "Downforce per newton of drag", "#8A949D", "{:.1f}")):
    v = [float(r[key]) for r in rows]
    a.bar(name, v, width=0.56, color=colour)
    for i, x in enumerate(v):
        a.text(i, x + 0.02 * max(v), text.format(x), ha="center")
    a.set(title=title, ylim=(0, 1.13 * max(v)), yticks=[])
    a.spines["left"].set_visible(False)
    a.tick_params(axis="x", length=0)
fig.savefig(ROOT / "images" / "forces.png")
