#!/usr/bin/env python3
"""Check the numbers printed in the three pieces against the CSVs that produced them.

Each line below builds a phrase from the harness outputs in data/results/, rounded
with the program's own to_fixed, and requires the piece to contain it. What no
phrase covers is listed at the end, so an unchecked number is visible.

Run:    python3 research/article/geomorphometry-2027/check_numbers.py
Exit:   non-zero if a phrase is missing.
"""
from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [os.path.join(REPO, "src"), os.path.join(REPO, "src", "harness")]

from bicycling_energy_model.jsfmt import to_fixed  # noqa: E402
from gm27_checks import COSTS, num, read  # noqa: E402
from skc_compare import med_of  # noqa: E402

G = {r["key"]: r["value"].split(";") for r in read("gm27_checks.csv")}
S = {r["key"]: r["value"] for r in read("e52_summary.csv")}
FORM = {r["form"]: r for r in read("e52_split.csv")}


def f(x, d=2, sign=False) -> str:
    s = to_fixed(float(x), d)
    if float(s) == 0:
        s = s.replace("-", "")
    return ("+" if sign and float(s) > 0 else "") + s.replace("-", "−")


def ci(lo, hi, d=2) -> str:
    return f"[{f(lo, d)}, {f(hi, d)}]"


def g(key, i, d=2, sign=False) -> str:
    return f(G[key][i], d, sign)


def eb(key, d=1) -> str:                       # "error (bias)"
    return f"{g(key, 1, d)} ({g(key, 4, d, True)})"


def piece1() -> list[str]:
    out = [f"{f(S['f3_test_med_abs'])}% and the median bias {f(S['f3_test_med_signed'], 2, True)}%",
           f"reaches {f(S['fbase_test_med_abs'])}%", f"$\\varepsilon = {f(S['eps'])}$ and $\\tau = {float(S['tau']):g}$ m",
           f"On {int(S['n_train']):,} rides with power meters", f"On {S['n_test']} rides kept aside",
           f"on {S['sign_win']} rides of {S['n_test']}", f"{f(S['twin_pct'], 0)}% have a training ride",
           f"over-predicts by {f(S['f1_test_med_signed'], 1)}%", f"{f(G['C.within'][0], 0)}% of rides fall within 5%",
           f"{f(G['C.share.air'][1], 0)}% of the energy to air, {f(G['C.share.rolling'][1], 0)}% to rolling and "
           f"{f(G['C.share.height'][1], 0)}% to net height",
           f"is {f(100 * float(G['C.s_star'][0]), 1)}% in the median ride", f"{f(G['C.s_star'][1], 0)} m of flat road",
           f"{f(FORM['F4']['c'], 1)} m per kilometre", f"$c = {f(FORM['F4']['c'], 1)}$ m/km"]
    for k in ("F1", "F2", "F3", "F4"):
        r, b = FORM[k], "**" if k == "F3" else ""
        q = k.lower() + "_test_med_"
        out.append(f"| {b}{k}{b} | {f(r['eps'])} | {b}{f(100 * float(r['cv']))} ± {f(100 * float(r['cv_se']))}{b} | "
                   f"{f(S[q + 'abs'])} {ci(S[q + 'abs_lo'], S[q + 'abs_hi'])} | {f(S[q + 'signed'], 2, True)} |")
    q = "fbase_test_med_"
    out.append(f"| {f(S[q + 'abs'])} {ci(S[q + 'abs_lo'], S[q + 'abs_hi'])} | {f(S[q + 'signed'], 2, True)} |")
    reg = {(r["region"][:2], r["arm"].strip('"')[0]): r for r in read("e60_regional.csv")}
    sp, eu = "D3", "D6"
    out += [f"want {f(reg[sp, 'B']['eps'])} and the European rides {f(reg[eu, 'B']['eps'])}",
            f"from {f(reg[sp, 'A']['test_med_abs'])} to {f(reg[sp, 'B']['test_med_abs'])}% and from "
            f"{f(reg[eu, 'A']['test_med_abs'])} to {f(reg[eu, 'B']['test_med_abs'])}%"]
    st = {r["param"].strip('"'): f(r["ST"]) for r in read("e50_sensitivity.csv")
          if r["scope"].startswith("empirical") and r["form"] == "F3"}
    out += [f"indices of {st['CdA']} and {st['m']}", f"is {st['Crr']} for", f"and {st['eps']} for $\\varepsilon$"]
    t = next(r for r in read("e54_transfer.csv") if r["donor"] == "ALL")     # its columns hold cost, lo, hi
    out.append(f"a median of {f(t['med_abs'])} percentage points {ci(t['pooled_med_abs'], t['own_best_med_abs'])}")
    agg = read("e52_aggregates.csv")
    x = [float(r["x_m"]) / 1000 for r in agg]
    out += [f"{len(agg):,} rides of at least 20 km", f"{f(med_of(x), 0)} km and {f(med_of([float(r['hplus']) for r in agg]), 0)} m of ascent",
            f"{sum(r['group'][:2] != 'D6' for r in agg):,} by three riders", f"{sum(r['group'][:2] == 'D6' for r in agg)} by four",
            f"on {f(100 * sum(r['crr_src'] == 'rider' for r in agg) / len(agg), 0)}% of rides"]
    return out


def piece2() -> list[str]:
    rows = (("Barometer", None, "own"), ("Survey, every 5 m", "igc5", "igc5"), ("… $\\sigma = 10$ m", "igc5s10", "igc5s10"),
            ("… $\\sigma = 30$ m", "igc5s30", "igc5s30"), ("Survey, every 30 m", "igc30", "igc30"),
            ("FABDEM, every 5 m", "fab5", "fab5"), ("FABDEM, every 30 m", "fab30", "fab30"))
    out = []
    for lab, asc, arm in rows:
        a = "1 | 1" if asc is None else f"{g('A.ascent.' + asc, 1)} | {g('A.ascent.' + asc, 2)}"
        out.append(f"| {lab} | {a} | {eb('A1.survey.ride.' + arm)} | {eb('A1.survey.pace.' + arm)} |")
    for lab, tag in (("Own", "ride"), ("Usual constants", "const"), ("… and power", "pace")):
        k = f"A1.FABDEM.{tag}."
        out.append(f"| {lab} | {g(k + 'own', 1)} | {g(k + 'fab30', 1)} | {g(k + 'fab30.vs_own', 1, 2, True)} "
                   f"{ci(*G[k + 'fab30.vs_own'][2:4])} |")
    for lab, key in (("Flattest", "flat"), ("Middle", "middle"), ("Hilliest", "hilly")):
        v = G[f"A4.{key}.ratio"]
        out.append(f"| {lab} third | {f(v[1], 1)} | {f(v[3])} → {f(v[4])} | {f(v[6])} → {f(v[7])} |")
    add = [float(G[f"A4.{k}.fab30.added"][0]) for k in ("flat", "middle", "hilly")]
    p, c0, c1 = "A1.FABDEM.pace.fab30", read("e52_summary.p1const.csv"), read("e52_summary.p1pace.csv")
    c0, c1 = ({r["key"]: r["value"] for r in c} for c in (c0, c1))
    allp = G["A5.all.pace.fab30"]
    out += [f"between {f(min(add), 0)} and {f(max(add), 0)} m of ascent",
            f"median error of {g(p, 1, 1)}% {ci(*G[p][2:4], 1)} and a bias of {g(p, 4, 1, True)}%",
            f"{f(allp[2], 0)}% of rides fall within 10% and {f(allp[3], 0)}% within 15%",
            f"{G[p + '.no_twin'][0]} rides unlike", f"the error is {g(p + '.no_twin', 1, 1)}%, against {g('A1.FABDEM.pace.own.no_twin', 1, 1)}%",
            f"FABDEM is {g('A5.Brazil.pace.fab30', 1, 1)}%", f"{g('A5.Europe.pace.fab30', 1, 1)}% for the European ones",
            f"it is {g('A5.Brazil.pace.own', 1, 1)} and {g('A5.Europe.pace.own', 1, 1)}%",
            f"goes from {f(S['fbase_test_med_abs'])}% with own inputs to {f(c0['fbase_test_med_abs'])}% with the usual constants "
            f"and {f(c1['fbase_test_med_abs'])}% with the usual power",
            f"from {f(S['f3_test_med_abs'])} to {f(c0['p1_same_rides_med_abs'])} and {f(c1['p1_same_rides_med_abs'])}%",
            f"these 160 rides by {f(-float(G['A1.survey.ride.own'][4]), 1)}%", f"adopts $\\varepsilon = {f(G['A2.FABDEM'][8])}$",
            f"$\\tau = {float(G['A2.FABDEM'][7]):g}$ m",
            f"closer on only {G['A2.FABDEM.ride.L2_vs_L1'][4]} of {sum(map(int, G['A2.FABDEM.ride.L2_vs_L1'][4:6]))} rides ($p = {g('A2.FABDEM.ride.L2_vs_L1', 6)}$)",
            f"on {G['A2.FABDEM.pace.L2_vs_L1'][4]} of {sum(map(int, G['A2.FABDEM.pace.L2_vs_L1'][4:6]))} with",
            f"($p = {g('A2.FABDEM.pace.L2_vs_L1', 6)}$)", f"On {G['A3.igc5.fail'][0]} rides", f"median error is {g('A3.igc5.fail', 1, 1)}%",
            f"against {g('A3.igc5.pass', 1, 1)}% on the other", f"more than {g('A3.igc5.fail', 2, 0)}%",
            f"({g('A3.igc5.fail', 3, 1)} against {g('A3.igc5.pass', 3, 1)}%)", f"{int(G['A.join'][0]):,} of the 2,039 rides",
            f"covers {int(G['A.ascent.igc5'][0]):,}", f"({int(G['A.ascent.fab30'][0]):,} rides)",
            f"is {g('A.ascent.igc5', 1)} times the barometer's for the survey", f"{g('A.ascent.fab30', 1)} times at 30 m steps and {g('A.ascent.fab5', 1)} times at 5 m",
            f"overshoots, to {g('A.ascent.igc5s30', 1)}", f"is {f(G['A.ascent.igc5s30'][1])} to {f(G['A.ascent.fab5'][1])} times",
            f"between {min(g('A.ascent.' + a, 2) for a in ('igc5', 'igc5s10', 'igc5s30', 'igc30', 'fab5', 'fab30'))} and "
            f"{max(g('A.ascent.' + a, 2) for a in ('igc5', 'igc5s10', 'igc5s30', 'igc30', 'fab5', 'fab30'))}",
            f"every 30 m, adds {g('A1.FABDEM.ride.fab30.vs_own', 1)} percentage points",
            f"adds {g('A1.FABDEM.ride.fab30.vs_own', 1)} points of error to the typical ride when read every 30 m (Table 3) and "
            f"{g('A1.FABDEM.ride.fab5.vs_own', 1)} points when read every 5 m",
            f"falls from {g('A2.FABDEM.ride.L1', 1)} to {g('A2.FABDEM.ride.L2', 1)}%",
            f"is {g('A1.FABDEM.pace.fab30.vs_own', 1)} points", f"from {g('A1.FABDEM.ride.own', 1)} to {g('A1.FABDEM.const.own', 1)}%",
            f"raises it to {g('A1.FABDEM.pace.own', 1)}%", f"from {g('A1.FABDEM.ride.own', 1, 1)} to {g('A1.FABDEM.pace.own', 1, 1)}%",
            f"With both changes it is {g(p, 1, 1)}%", f"{G['A1.FABDEM.n'][0]} with FABDEM", f"the {G['A1.survey.n'][0]} of them",
            f"{f(G['A4.flat.ratio'][6])} times", f"{f(G['A4.hilly.ratio'][6])} times",
            f"$\\varepsilon = {f(FORM['F3']['eps'], 3)}$"]
    return out


def piece3() -> list[str]:
    k = {n: G[f"B2.kappa.{n}"] for n in (4, 8, 16, 32)}
    pair = lambda a, b=None: (eb("B1.survey." + a), eb("B1.FABDEM." + (b or a)))
    test = {r["ride"] for r in read("e73_gridpath.csv")}
    rows = read("e73_gridpath.csv")
    from e52_split import load, split
    held = {r["ride"] for r in split(load(""))[1]}
    r128 = []
    for pop, ch in (("pop_igc", "igc5"), ("pop_fab", "fab30")):
        v = [num(r, f"{ch}_n128_v2") for r in rows if num(r, pop) == 1 and r["ride"] in held]
        r128.append(f"{f(med_of([abs(x) for x in v]), 1)} ({f(med_of(v), 1, True)})")
    line = lambda lab, a, b, s="": f"| {s}{lab}{s} | {s}{a}{s} | {s}{b}{s} |"
    i, j, m = COSTS.index("ef1"), COSTS.index("ef2"), COSTS.index("ef4L")
    s32, f32 = ([float(x) for x in G[f"B3.{n}.32"]] for n in ("survey", "FABDEM"))
    ed = {r["ride"]: r for r in read("e72_edgegrain.csv")}
    pin = lambda ch, eu: med_of([num(r, "cn_" + ch) for r in rows if num(r, "cn_" + ch) == num(r, "cn_" + ch)
                                 and (r["group"][:2] == "D6") == eu])
    out = ["| $\\kappa_n$, eq. (2) | " + " | ".join(f(k[n][0], 3) for n in k) + " |",
           "| Paths on the survey | " + " | ".join(f(k[n][1], 3) for n in k) + " |",
           "| Paths on FABDEM | " + " | ".join(f(k[n][2], 3) for n in k) + " |",
           line("Raw, $n = 8$, G", *pair("raw8")), line("Raw, $n = 128$, G", *r128),
           line("Smoothed, $n = 8$, G", eb("B2.survey.8.plain"), eb("B2.FABDEM.8.plain")),
           line("Same, distance ÷ $\\kappa_8$", eb("B2.survey.8.kappa"), eb("B2.FABDEM.8.kappa")),
           line("Smoothed, $n = 16$, G", eb("B2.survey.16.plain"), eb("B2.FABDEM.16.plain")),
           line("Smoothed, $n = 32$, N", *pair("selected"), s="**"), line("Formula on the barometer", *pair("route_law")),
           f"error is {g('B1.survey.selected', 1, 1)}% {ci(*G['B1.survey.selected'][2:4], 1)} on the survey and "
           f"{g('B1.FABDEM.selected', 1, 1)}% {ci(*G['B1.FABDEM.selected'][2:4], 1)} on FABDEM",
           f"is {g('B1.survey.raw8', 1, 0)}% (5 m survey) and {g('B1.FABDEM.raw8', 1, 0)}% (30 m FABDEM)",
           f"to {g('B1.survey.selected', 1, 1)} and {g('B1.FABDEM.selected', 1, 1)}% on held-out",
           f"gives {g('B1.survey.route_law', 1, 1)} and {g('B1.FABDEM.route_law', 1, 1)}%",
           f"from {g('B2.survey.8.plain', 1, 1)} to {g('B2.survey.8.kappa', 1, 1)}% and from {g('B2.FABDEM.8.plain', 1, 1)} to {g('B2.FABDEM.8.kappa', 1, 1)}%",
           f"({g('B2.FABDEM.8.kappa', 1, 1)} against {g('B2.FABDEM.8.plain', 1, 1)}%)", f"better by {g('B2.FABDEM.8k_vs_16', 1, 1)} points",
           f"on {G['B2.survey.8.change'][4]} of {G['B2.survey.8.change'][0]} rides", f"on {G['B2.survey.8k_vs_16'][4]}.",
           f"distance charge by {f(k[8][0], 3)}", f"by {g('B1.survey.raw16', 1, 0)} and {g('B1.FABDEM.raw16', 1, 0)}%",
           f"gives {g('B1.survey.raw16_f3', 1, 1)}% on the survey and {g('B1.FABDEM.raw16_f3', 1, 1)}% on FABDEM",
           f"from {f(min(s32), 1)} to {f(max(s32), 1)}% on the survey and from {f(min(f32), 1)} to {f(max(f32), 1)}% on FABDEM",
           f"gives {f(s32[i], 1)} and {f(f32[i], 1)}%, against {f(s32[j], 1)} and {f(f32[j], 1)}%",
           f"{int(G['B1.survey.pick'][0]):,} rides and 133 configurations", f"{int(G['B1.FABDEM.pick'][0]):,} and 84 for FABDEM",
           f"the {G['B1.survey.pick'][1]} and {G['B1.FABDEM.pick'][1]} rides", f"{sum(num(r, 'pop_igc') == 1 for r in rows):,} rides on the 5 m",
           f"{sum(num(r, 'pop_fab') == 1 for r in rows):,} on the global", f"about {f(pin('igc5s30', False), 1)} m/km",
           f"{f(pin('fab30s30', False), 1)} (São Paulo riders) and {f(pin('fab30s30', True), 1)} m/km",
           f"from {f(med_of([num(r, 'v2_d30') for r in ed.values()]), 1, True)} to {f(med_of([num(r, 'patch30') for r in ed.values()]), 1)}%",
           f"smoothing at $\\sigma = {G['B1.survey.pick'][2][-2:]}$ m, $n = {G['B1.survey.pick'][3]}$ and cost N",
           f"$\\varepsilon = {f(FORM['F4']['eps'])}$"]
    assert G["B1.survey.pick"][2:5] == ["igc5s30", "32", "ef4L"] and G["B1.FABDEM.pick"][2:5] == ["fab30s30", "32", "ef4L"]
    assert s32[m] == min(s32) and test
    return out


def main() -> None:
    bad = 0
    for name, fn in (("gm27-1-closed-form", piece1), ("gm27-2-planning", piece2), ("gm27-3-grid", piece3)):
        with open(os.path.join(HERE, name + ".md"), encoding="utf-8") as fh:
            text = fh.read().split("\n# References")[0].replace("\u00a0", " ")
        left, want = text, fn()
        for w in want:
            if w not in text:
                bad += 1
                print(f"  MISSING in {name}: {w}")
            left = left.replace(w, "§")
        rest = re.findall(r"[^\n§]{0,28}(?<![\w.])\d+(?:[.,]\d+)+(?!\w)[^\n§]{0,14}", left)
        print(f"{name}: {len(want)} phrases checked; decimals not covered by one:")
        for r in rest:
            print(f"      …{r.strip()}…")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
