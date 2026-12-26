#!/usr/bin/env python3
"""Figures of the three Geomorphometry 2027 pieces (column width).

Every plotted value is computed here from the harness CSVs in data/results/, with
the harness's own functions; nothing is typed in. Aggregates only: no ride, rider
or place can be read off a figure. The schematic of piece 1 draws a made-up
profile, passed through the engine's own deadband filter.

Run:    python3 research/article/geomorphometry-2027/make_figures.py [0 1 2 3]
        (needs matplotlib)
Output: fig-gm27-{0,1,2,3}.png (400 dpi) beside this file, and the plotted values
        on the console. 0 is the schematic.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [os.path.join(REPO, "src"), os.path.join(REPO, "src", "harness")]

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from bicycling_energy_model import deadband, is_finite  # noqa: E402
from bicycling_energy_model.jsfmt import to_fixed  # noqa: E402
from e52_build import TAU_GRID  # noqa: E402
from e52_split import C_PUB, EPS_BOUNDS, e_form, load, pct, published, split  # noqa: E402
from gm27_checks import E41_TAUS, kappa, num, read  # noqa: E402
from skc_compare import med_of  # noqa: E402

BLUE, ORANGE, AQUA, VIOLET = "#257de0", "#f47230", "#00b894", "#6a4ce2"
INK, SOFT, GRID = "#191919", "#666666", "#e4e4e4"
W = 3.31                                        # the text column, inches

plt.rcParams.update({
    "font.family": "Liberation Sans", "mathtext.fontset": "custom", "mathtext.it": "Liberation Sans:italic", "mathtext.rm": "Liberation Sans",
    "font.size": 7, "axes.titlesize": 7,
    "axes.labelsize": 7, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5,
    "axes.edgecolor": SOFT, "axes.linewidth": 0.5, "axes.labelcolor": INK,
    "text.color": INK, "xtick.color": SOFT, "ytick.color": SOFT,
    "xtick.labelcolor": INK, "ytick.labelcolor": INK, "xtick.major.width": 0.5,
    "ytick.major.width": 0.5, "xtick.major.size": 2, "ytick.major.size": 2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.5, "axes.axisbelow": True,
    "lines.linewidth": 1.3, "lines.solid_capstyle": "round", "legend.frameon": False,
    "legend.fontsize": 6.5, "legend.handlelength": 1.4, "legend.borderaxespad": 0.2,
    "legend.labelspacing": 0.25, "legend.handletextpad": 0.5,
})
DOT = dict(marker="o", ms=4, mec="white", mew=0.6)


def save(fig, name: str) -> None:
    fig.savefig(os.path.join(HERE, name), dpi=400)
    plt.close(fig)
    print(f"  wrote {name}")


def title(ax, text: str) -> None:
    ax.set_title(text, loc="left", pad=3, fontweight="bold")


def calibrate(rows: list[dict], ti: int) -> tuple[float, float]:
    """e52_split.eps_optimum and cv_loss for F3 at one threshold: same grid, same
    refinement, same fixed population, on arrays (E is linear in eps)."""
    lo, hi = EPS_BOUNDS
    at = lambda e: np.array([e_form(r, "F3", e, C_PUB, ti) for r in rows])
    e0, e1, emp = at(0.0), at(1.0), np.array([r["emp"] for r in rows])
    ok = (at(lo) > 0) & (at(hi) > 0)
    e0, e1, emp = e0[ok], e1[ok], emp[ok]
    loss = lambda e: float(np.abs(np.log((e0 + e * (e1 - e0)) / emp)).mean())
    for _ in range(5):
        step = (hi - lo) / 200
        best = min((lo + i * step for i in range(201)), key=loss)
        lo, hi = best - step, best + step
    return best, loss(best)


def figure0() -> None:
    print("figure 0 (schematic)")
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, 1.62), layout="constrained",
                               gridspec_kw={"width_ratios": (1.35, 1)})
    seg = ((0, 18, 0, 0, SOFT), (18, 44, 0, 30, ORANGE), (44, 62, 30, 6, AQUA), (62, 82, 6, 6, SOFT),
           (82, 100, 6, -6, AQUA))
    for x0, x1, h0, h1, col in seg:
        t = np.linspace(0, 1, 60)
        a.plot(x0 + (x1 - x0) * t, h0 + (h1 - h0) * (3 * t ** 2 - 2 * t ** 3), color=col, lw=1.8)
    a.text(28, 20, r"$+\,\beta h_+$", ha="right")
    a.text(57, 22, r"$-\,\varepsilon\beta h_-$", ha="left")
    for y, lab, spans, col in ((-17, "rolling", ((0, 100),), BLUE), (-25, "air", ((0, 18), (44, 100)), VIOLET)):
        for x0, x1 in spans:
            a.plot((x0, x1), (y, y), color=col, lw=3.2, solid_capstyle="butt")
        a.text(-2, y, lab, ha="right", va="center", fontsize=6.5)
    a.set(xlim=(-19, 102), ylim=(-30, 36))
    x = np.linspace(0, 100, 401)
    h = 7 * np.sin(x / 100 * 2 * np.pi * 0.95 - 0.5) + 1.0 * np.sin(x * 0.83) + 0.8 * np.sin(x * 1.61 + 1)
    tau = 2.6
    y = np.array(deadband(list(h), tau))
    b.fill_between(x, h - tau, h + tau, color=GRID, lw=0)
    b.plot(x, h, color=SOFT, lw=0.8, label="profile")
    b.plot(x, y, color=BLUE, lw=1.4, label="filtered")
    b.text(82, 5.6, r"$\pm\,\tau$ band", fontsize=6.5, ha="center")
    b.legend(loc="lower left")
    b.set(ylim=(-13.5, 12))
    title(a, "a  Charges along a route")
    title(b, "b  Threshold filter")
    for ax in (a, b):
        ax.set_xticks([]), ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
    save(fig, "fig-gm27-0.png")


def figure1() -> None:
    print("figure 1")
    pub = published("")
    train, test = split(load(""))
    taus, los, eps = [], [], []
    for i, t in enumerate(TAU_GRID):
        e, v = calibrate(train, i)
        taus.append(t), eps.append(e), los.append(v)
        print(f"    tau {t:g}: loss {to_fixed(los[-1], 5)}, eps {to_fixed(e, 3)}")
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, 1.72), layout="constrained")
    a.plot(taus, [100 * v for v in los], color=BLUE, **DOT)
    for t, dy, ha, dx in ((0.0, 0.03, "left", 0.35), (2.0, 0.06, "left", 0.2),
                          (6.0, -0.115, "center", 0), (12.0, 0.055, "right", 0.3)):
        i = taus.index(t)
        a.text(t + dx, 100 * los[i] + dy, f"ε {to_fixed(eps[i], 2)}", ha=ha, fontsize=6.5)
    a.set(xlabel="threshold τ (m)", ylabel="training loss (× 100)", xlim=(-0.5, 12.6),
          ylim=(5.2, 6.45), xticks=(0, 3, 6, 9, 12))
    title(a, "a  Calibration")
    eps1 = next(num(r, "eps") for r in read("e52_split.csv") if r["form"] == "F1")
    curves = (("simulation", [100 * (r["canon_kj"] - r["emp"]) / r["emp"] for r in test], SOFT, "--"),
              ("F1", pct(test, "F1", eps1), ORANGE, "-"),
              ("F3", pct(test, "F3", pub["eps"], pub["c"], pub["ti"]), BLUE, "-"))
    for name, v, col, ls in curves:
        s = sorted(abs(x) for x in v)
        b.plot([0] + s, [100 * i / len(s) for i in range(len(s) + 1)], color=col, ls=ls,
               lw=1.1, label=name)
        print(f"    {name}: median {to_fixed(med_of(s), 2)}, within 5% "
              f"{to_fixed(100 * sum(x <= 5 for x in s) / len(s), 1)}, within 10% "
              f"{to_fixed(100 * sum(x <= 10 for x in s) / len(s), 1)}  (n = {len(s)})")
    b.set(xlabel="error |Δ%|", ylabel="held-out rides (%)", xlim=(0, 15), ylim=(0, 100),
          xticks=(0, 5, 10, 15), yticks=(0, 25, 50, 75, 100))
    b.legend(loc="lower right")
    title(b, "b  Validation")
    save(fig, "fig-gm27-1.png")


def figure2() -> None:
    print("figure 2")
    walk = [r for r in read("e41_dem_route.E41_POPp1_E41_D61.csv")
            if num(r, "dataOK") == num(r, "g1_track") == num(r, "g2_valid") == 1]
    keys = dict(read_pairs())
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, 1.85), layout="constrained",
                               gridspec_kw={"width_ratios": (1, 1.12)})
    arms = (("igc5", "survey, 5 m", BLUE), ("igc5s30", "survey, σ 30 m", AQUA),
            ("fab30", "FABDEM, 30 m", ORANGE))
    cols = ["hplus"] + [f"hplus_t{i}" for i in range(len(E41_TAUS))]
    xs = (0.0,) + E41_TAUS
    rs = [r for r in walk if all(num(r, f"{k}_ok") == 1 for k in ("own", "igc5", "igc5s30", "fab30"))]
    a.axhline(1, color=SOFT, lw=0.9, ls=(0, (5, 3)))
    a.text(6.2, 0.975, "barometer", ha="right", va="top", fontsize=6.5)
    for arm, lab, col in arms:
        y = [med_of([num(r, f"{arm}_{c}") / num(r, f"own_{c}") for r in rs
                     if num(r, f"own_{c}") > 0]) for c in cols]
        a.plot(xs, y, color=col, label=lab, **DOT)
        print(f"    {lab}: " + ", ".join(f"{t:g}→{to_fixed(v, 3)}" for t, v in zip(xs, y))
              + f"  (n = {len(rs)})")
    a.set(xlabel="threshold τ (m)", ylabel="ascent ÷ barometer’s", ylim=(0.85, 1.75),
          xlim=(-0.35, 6.4), xticks=(0, 2, 4, 6))
    a.legend(loc="upper right")
    title(a, "a  Ascent")
    src = (("own", "barometer", SOFT),) + arms
    for j, (arm, lab, col) in enumerate(src):
        for i, tag in enumerate(("ride", "const", "pace")):
            v = [float(q) for q in keys[f"A1.survey.{tag}.{arm}"].split(";")]
            x = i + (j - 1.5) * 0.17
            b.plot([x, x], v[2:4], color=col, lw=1.1)
            b.plot(x, v[1], color=col, label=lab if i == 0 else None, ls="none", **DOT)
            print(f"    {tag:<5} {lab}: {to_fixed(v[1], 2)} [{to_fixed(v[2], 2)}, {to_fixed(v[3], 2)}]")
    b.set(ylabel="held-out error, median |Δ%|", ylim=(0, 10.5), xlim=(-0.5, 2.5),
          yticks=(0, 2, 4, 6, 8, 10))
    b.set_xticks((0, 1, 2), ("ride’s\nown", "rider’s\nconstants", "… and\npower"))
    b.grid(axis="x", visible=False)
    b.plot([], [])
    b.legend(handles=[b.get_lines()[1]], labels=["barometer"], loc="upper left")
    title(b, "b  Energy")
    save(fig, "fig-gm27-2.png")


def read_pairs():
    return ((r["key"], r["value"]) for r in read("gm27_checks.csv"))


def figure3() -> None:
    print("figure 3")
    test = {r["ride"] for r in split(load(""))[1]}
    rows = [r for r in read("e73_gridpath.csv") if r["ride"] in test]
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.05), layout="constrained", sharey=True)
    nd = (4, 8, 16, 32, 64, 128)
    ks = {n: kappa(n) for n in nd}

    def corr(r, cfg, n):
        a = num(r, "alpha_kjm") * num(r, cfg + "_x")
        flat = a - (num(r, cfg + "_ef1") - num(r, cfg + "_ef2")) * num(r, "emp") / 100
        return num(r, cfg + "_v2") - 100 * (1 - 1 / ks[n]) * flat / num(r, "emp")

    for ax, name, pop, raw, sm in ((axes[0], "a  Survey, 5 m", "pop_igc", "igc5", "igc5s30"),
                                   (axes[1], "b  FABDEM, 30 m", "pop_fab", "fab30", "fab30s30")):
        rs = [r for r in rows if num(r, pop) == 1]
        for lab, col, mk, f in (
                ("raw map", ORANGE, "o", lambda r, n: num(r, f"{raw}_n{n}_v2")),
                ("smoothed", BLUE, "s", lambda r, n: num(r, f"{sm}_n{n}_v2")),
                (r"smoothed, ÷ $\kappa_n$", AQUA, "^", lambda r, n: corr(r, f"{sm}_n{n}", n)),
                ("smoothed, noise-corrected", VIOLET, "D", lambda r, n: num(r, f"{sm}_n{n}_ef4L"))):
            y = []
            for n in nd:
                v = [f(r, n) for r in rs]
                assert all(map(is_finite, v))
                y.append(med_of([abs(q) for q in v]))
            ax.plot(range(len(nd)), y, color=col, label=lab, marker=mk, ms=3.6 if mk != "D" else 3.2,
                    mec="white", mew=0.5)
            print(f"    {name} {lab}: " + ", ".join(f"{n}→{to_fixed(v, 2)}" for n, v in zip(nd, y))
                  + f"  (n = {len(rs)})")
        ax.set_yscale("log")
        ax.set_yticks((3, 5, 10, 20, 50), ("3", "5", "10", "20", "50"))
        ax.minorticks_off()
        ax.set_xticks(range(len(nd)), nd)
        ax.set(xlabel="move directions n", ylim=(2.6, 90))
        title(ax, name)
    axes[0].set_ylabel("held-out error, median |Δ%|")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="outside lower center", ncols=2, columnspacing=1.2)
    save(fig, "fig-gm27-3.png")


if __name__ == "__main__":
    for f in (figure0, figure1, figure2, figure3):
        if len(sys.argv) < 2 or f.__name__[-1] in sys.argv[1:]:
            f()
