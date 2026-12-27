#!/usr/bin/env python3
"""Geomorphometry 2027 — the two checks the three short papers need and no entry holds.

REGISTERED BEFORE ANY RUN (the commit that adds this file is the timestamp).
Pure arithmetic on per-ride CSVs that already exist: no track is parsed, no
raster is read, no published file is written. Two gaps in the drafts are closed.

Every constant is read from the CSV that produced it. The split is Entry 52's
(seed 48: 1,734 training rides, 305 held out). Accuracy is the median over rides
of |D%| with the median signed D% beside it; intervals are stratified by rider,
as in paper 1's Table 3. Selection uses the program's fitting loss, the mean
|log(Ehat/E)|, on TRAINING rides only.

CHECK A — THE PLANNER ON A MAP (piece 2)
  Entry 71 swaps the barometer for a DEM but keeps the ride's own constants.
  Entry 76 takes the ride's own constants away but keeps its barometer. A
  planner has neither. The check crosses the two:
      elevation   {barometer, survey 5 m, survey 5 m smoothed at 30 m, survey
                  sampled at 30 m, FABDEM sampled at 5 m, FABDEM at 30 m}
    x inputs      {ride: constants inverted from the ride (P0);
                   const: rider medians for m, Crr, CdA;
                   pace: rider medians for the regime powers as well}
  with paper 1's published law (F3, its eps and tau) unchanged in every cell.
  A1  HEADLINE   held-out rides under `pace` with DEM elevation. A measurement:
                 no decision rule, printed whatever it is.
  A2  RECALIBRATION, `ride` inputs, training rides, per raster (survey, FABDEM):
        L0  the raster sampled at 5 m, nothing changed
        L1  the best sampling / smoothing arm, tau and eps as published
        L2  the best arm x tau in {2, 3, 4.5, 6} with eps refitted
      RULE  take L1 over L0, or L2 over L1, only if the training loss falls by
            more than one standard error of the better level's loss.
  EXPECTATION, for the record: under `ride` the DEM adds up to 1.5 points; under
  `pace` it adds less than half a point on the survey, because the unknown
  effort (about 7.5% by itself) dominates.

CHECK B — THE GRID CONFIGURATION, CHOSEN AND SCORED ON DIFFERENT RIDES (piece 3)
  Paper 3's default (grade-local refund, map smoothed at 30 m, 16 directions)
  was chosen by a contest scored on the rides it is reported on. Here the
  choice is made on training rides and scored once on held-out rides.
  B1  candidates, per raster: every chain x directions {4..128} x the seven
      edge costs of Entries 73-74 (v2, ef1, ef2, ef4L, exSP, exGI, exVD).
      RULE  lowest training loss; among candidates within one standard error of
            it, the fewest directions; ties by loss.
  B2  THE METRICATION CONSTANT. On a square lattice with n move directions the
      mean elongation of a straight line over uniformly spread headings is a
      number, kappa_n (4/pi for n = 4; 8(sqrt 2 - 1)/pi = 1.0548 for n = 8).
      PREDICTION  the matched paths' median elongation equals kappa_n within
                  0.005 for n = 4, 8, 16.
      The corrected cost divides the distance charge, and only that, by kappa_n.
      The refund keeps the lattice grade, and eps0 = 0.13 > 1 - 1/kappa_8 keeps
      every edge non-negative, so the correction is exact on stored columns:
          E_corr = E_v2 - (1 - 1/kappa_n) * (alpha_r x + alpha_a x_flat).
      RULE  the correction is worth printing as a recommendation only if, at the
            B1 smoothing and n = 8, the paired held-out change in |D%| is
            negative with a 95% interval that excludes zero on BOTH rasters.

DRIFT GATES (the run stops if one fails): paper 1's held-out F3 (3.24), Entry
76's `pace` row (7.51), Entry 71's Table-1 cells (3.8 / 4.1 / 4.0 / 4.5 / 5.1),
Entry 74's default cells (3.31 / 5.05); the e41-to-e52 join must be one to one;
F3 rebuilt from the e41 walk on the ride's own barometer must agree with the
published chain's per-ride D% to 0.25 points at the median ride.

CORRECTIONS AFTER THE FIRST RUN (the rules above are unchanged)
  - beta is taken from the mass; components in the cache are joules; the ascent
    ratio skips the one ride that records no ascent. The rebuild gate caught it.
  - A2's loss. The first run let a ride whose predicted energy goes negative
    enter as log(1e-6). Two pure descents (22 km, 1.0 and 1.5 km of net drop)
    then decided the FABDEM row (loss SE 0.0127 against 0.003) and the rule took
    L2. The registered loss is the program's, which excludes, once and for every
    candidate, a ride some candidate can push to zero energy. That exclusion was
    missing and is now applied (7 of 1,551 training rides leave). The held-out
    rows had been seen by then.
  - B1's candidates are the configurations Entry 73 ran (igc30 has n = 8 only).
  - kappa_n has a closed form, (1/pi) * sum tan(phi_i / 2) over the angles phi_i
    between neighbouring moves; the numerical mean agreed to 1e-9 and was dropped.
  - A3 was added after the first run and is descriptive: the G3 screen (a step
    over 10 m in 5 m), read per raster, with the barometer on the SAME rides.
  - Added while the pieces were being written, all descriptive: A4 (the DEM-to-
    barometer ascent ratio by hilliness, in thirds of the barometer's own
    filtered ascent per km, and what the DEM adds per km); A5 (held-out FABDEM
    against barometer by region, and the shares of rides within 10 and 15%); B3
    (all seven edge costs at three direction counts); check C (piece 1: where F3
    puts the energy, the grade s*, shares of held-out rides within 5 and 10%).
  - B4, added for the journal entry, descriptive: v2 against ef4L on ALL rides,
    by the median and by the fitting loss, because the two disagree.

Journal: Entry 78.

Run:    python3 src/harness/gm27_checks.py        (about 30 s)
Output: data/results/gm27_checks.csv (key, value) + the console tables.
"""

from __future__ import annotations

import csv
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, HERE)

from bicycling_energy_model import is_finite  # noqa: E402
from bicycling_energy_model.engines import G  # noqa: E402
from bicycling_energy_model.jsfmt import to_fixed  # noqa: E402

from e52_build import GROUPS  # noqa: E402
from e52_split import (SEED, has_twin, load, pct, published,  # noqa: E402
                       split)
from e73_gridpath import build_moves  # noqa: E402
from perride_invert import KEFF, RESULTS  # noqa: E402
from skc_compare import boot_ci_strat as _boot_ref  # noqa: E402
from skc_compare import med_of, quant, sign_p  # noqa: E402

SEED_GM = 57                       # 42..56 are taken (e52_split.py)
E41_TAUS = (2.0, 3.0, 4.5, 6.0)    # the walk's deadband grid
EPS_F41 = 0.20                     # the flat eps the walk's f5f columns carry
CORPUS = {"ppaz": "D3", "jaam": "D4", "danlessa": "D5"}
SURVEY = ("igc5", "igc5s10", "igc5s30", "igc30")
FABDEM = ("fab5", "fab30")
INPUTS = (("ride", ""), ("const", ".p1const"), ("pace", ".p1pace"))
COSTS = ("v2", "ef1", "ef2", "ef4L", "exSP", "exGI", "exVD")
NDIRS = (4, 8, 16, 32, 64, 128)
CHAINS = {"survey": ("igc5", "igc5s10", "igc5s30", "igc30"),
          "FABDEM": ("fab30", "fab30s30")}

OUT: list[tuple[str, str]] = []


def put(key: str, val) -> None:
    OUT.append((key, val if isinstance(val, str) else repr(val)))


def boot_ci_strat(groups: list[list[float]], seed: int, B: int = 10000) -> tuple:
    """skc_compare.boot_ci_strat, vectorised: the same mulberry32 stream in the
    same order, so the same interval to the last digit (gated in main)."""
    n = sum(map(len, groups))
    a = (np.arange(1, B * n + 1, dtype=np.uint64) * np.uint64(0x6D2B79F5)
         + np.uint64(seed)) & np.uint64(0xFFFFFFFF)
    m, one = np.uint64(0xFFFFFFFF), np.uint64(1)
    t = ((a ^ (a >> np.uint64(15))) * (one | a)) & m
    t = ((t + (((t ^ (t >> np.uint64(7))) * (np.uint64(61) | t)) & m)) & m) ^ t
    u = (((t ^ (t >> np.uint64(14))) & m) / 4294967296.0).reshape(B, n)
    cols, at = [], 0
    for g in groups:
        v = np.asarray(g)
        cols.append(v[(u[:, at:at + len(g)] * len(g)).astype(np.int64)])
        at += len(g)
    st = np.sort(np.median(np.concatenate(cols, axis=1), axis=1))
    return float(st[math.floor(0.025 * B)]), float(st[math.ceil(0.975 * B) - 1])


def num(r: dict, k: str) -> float:
    try:
        return float(r[k])
    except (KeyError, TypeError, ValueError):
        return float("nan")


def gate(name: str, got: float, want: float, tol: float) -> None:
    ok = abs(got - want) <= tol
    print(f"  {'GATE-OK  ' if ok else 'GATE-FAIL'} {name}: {to_fixed(got, 3)} "
          f"(expected {want} within {tol})")
    if not ok:
        raise SystemExit(f"drift gate failed: {name}")


def read(name: str) -> list[dict]:
    with open(os.path.join(RESULTS, name), encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def summary(key: str, rows: list[dict], err: list[float], show: str = "") -> dict:
    """Median |D%| and median D%, with rider-stratified intervals."""
    by = {}
    for r, e in zip(rows, err):
        by.setdefault(r["group"], []).append(e)
    gs = [by[g] for g in GROUPS if g in by]
    a = boot_ci_strat([[abs(x) for x in g] for g in gs], SEED)
    s = boot_ci_strat(gs, SEED + 1)
    out = {"n": len(err), "abs": med_of([abs(e) for e in err]), "sgn": med_of(err),
           "a": a, "s": s}
    put(key, f"{len(err)};{out['abs']};{a[0]};{a[1]};{out['sgn']};{s[0]};{s[1]}")
    print(f"    {show or key:<44} n={len(err):>4}  {to_fixed(out['abs'], 2):>6} "
          f"[{to_fixed(a[0], 2)}, {to_fixed(a[1], 2)}]  {to_fixed(out['sgn'], 2):>6} "
          f"[{to_fixed(s[0], 2)}, {to_fixed(s[1], 2)}]")
    return out


def paired(key: str, rows: list[dict], a: list[float], b: list[float], show: str) -> None:
    """b minus a in |D%|, per ride."""
    d = [abs(y) - abs(x) for x, y in zip(a, b)]
    by = {}
    for r, v in zip(rows, d):
        by.setdefault(r["group"], []).append(v)
    ci = boot_ci_strat([by[g] for g in GROUPS if g in by], SEED_GM)
    lo, hi = sum(v < 0 for v in d), sum(v > 0 for v in d)
    put(key, f"{len(d)};{med_of(d)};{ci[0]};{ci[1]};{lo};{hi};{sign_p(lo, hi)}")
    print(f"    {show:<44} n={len(d):>4}  median {to_fixed(med_of(d), 2):>6} pp "
          f"[{to_fixed(ci[0], 2)}, {to_fixed(ci[1], 2)}]; closer on {lo} of {lo + hi} "
          f"(p = {to_fixed(sign_p(lo, hi), 4)})")


def loss(err: list[float]) -> tuple[float, float]:
    """Mean |log ratio| and its standard error over rides."""
    v = [abs(math.log(max(1e-6, 1 + e / 100))) for e in err]
    m = sum(v) / len(v)
    return m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))


# ------------------------------------------------------------------ check A

def walk_geometry(r: dict, arm: str) -> dict | None:
    """x, and per tau the filtered totals and the flat distance. The tau grid's
    flat distance is not stored; the walk's f5f column carries it, because
    f5f = roll + aero(tau) + beta (H - T) - 0.20 beta (D - T)."""
    if num(r, f"{arm}_ok") != 1:
        return None
    x, beta = num(r, f"{arm}_X"), num(r, f"{arm}_reg_beta")
    roll, aair, emp = num(r, f"{arm}_reg_a_roll"), num(r, f"{arm}_reg_a_aero"), num(r, "emp")
    g = {"x": x, "hplus": num(r, f"{arm}_hplus"), "hminus": num(r, f"{arm}_hminus"), "tau": {}}
    for i, tau in enumerate(E41_TAUS):
        up, dn = num(r, f"{arm}_hplus_t{i}"), num(r, f"{arm}_hminus_t{i}")
        toll = num(r, f"{arm}_reg_toll_t{i}")
        e = emp * (1 + num(r, f"{arm}_reg_f5f_t{i}") / 100) * 1000
        air = e - roll * x - beta * (up - toll) + EPS_F41 * beta * (dn - toll)
        xf = air / aair if aair > 0 else float("nan")
        if not all(map(is_finite, (up, dn, xf))):
            return None
        g["tau"][tau] = (min(max(xf, 0.0), x), up, dn)
    return g


def rates(r: dict) -> tuple[float, float, float]:
    """alpha_r, alpha_a, beta in J/m. beta comes from the mass, by definition:
    one ride records no ascent at all, so climb / hplus is undefined there."""
    return (r["f1_roll"] / r["x_m"], r["f1_aero"] / r["x_m"],
            r["m_hat"] * G / KEFF)


def law(rt, g: dict, tau: float, eps: float, emp: float) -> float:
    xf, up, dn = g["tau"][tau]
    e = (rt[0] * g["x"] + rt[1] * xf + rt[2] * (up - eps * dn)) / 1000
    return 100 * (e - emp) / emp


def check_a(train_ids: set, test_ids: set, pub: dict, tau: float, twinless: set) -> None:
    print("\nCHECK A — the planner on a map")
    caches = {tag: {r["ride"]: r for r in load(sfx)} for tag, sfx in INPUTS}
    base = caches["ride"]
    index: dict[tuple, list[dict]] = {}
    for r in base.values():
        index.setdefault((r["group"][:2], round(r["emp"], 2)), []).append(r)
    rows, seen, missed, clash = [], set(), 0, 0
    for r in read("e41_dem_route.E41_POPp1_E41_D61.csv"):
        if not (num(r, "dataOK") == num(r, "g1_track") == num(r, "g2_valid") == 1):
            continue
        d = CORPUS.get(r["corpus"], "D6")
        e = num(r, "emp")
        hits = [q for k in (-0.01, 0.0, 0.01) for q in index.get((d, round(e + k, 2)), [])
                if abs(q["emp"] - e) < 0.002 and abs(q["x_m"] / 1000 - num(r, "km")) < 0.02 * num(r, "km")]
        hits = list({q["ride"]: q for q in hits}.values())
        if len(hits) != 1:
            missed += not hits
            clash += len(hits) > 1
            continue
        if hits[0]["ride"] in seen:
            raise SystemExit("join is not one to one")
        seen.add(hits[0]["ride"])
        geo = {a: walk_geometry(r, a) for a in ("own",) + SURVEY + FABDEM}
        rows.append({"ride": hits[0]["ride"], "group": hits[0]["group"], "emp": hits[0]["emp"],
                     "geo": geo, "walk": r})
    print(f"  joined {len(rows)} rides of the walk's primary population to the chain "
          f"({missed} without a partner, {clash} ambiguous)")
    put("A.join", f"{len(rows)};{missed};{clash}")

    for arm, pool, want in (("own", "br", 3.8), ("igc5", "br", 4.1), ("igc5s30", "br", 4.0),
                            ("fab30", "br", 4.5), ("fab5", "br", 5.1), ("fab30", "eu", 4.1)):
        v = [abs(num(r, f"{arm}_reg_f3d")) for r in
             read("e41_dem_route.E41_POPp1_E41_D61.csv")
             if num(r, "dataOK") == num(r, "g1_track") == num(r, "g2_valid") == 1
             and (r["corpus"] == "skc") == (pool == "eu") and num(r, f"{arm}_ok") == 1]
        gate(f"Entry 71 {arm} ({pool})", med_of(v), want, 0.051)

    def err(rs, arm, tag, t=tau, eps=pub["eps"]):
        return [law(rates(caches[tag][r["ride"]]), r["geo"][arm], t, eps, r["emp"]) for r in rs]

    own = [r for r in rows if r["geo"]["own"]]
    want = dict(zip(base, pct(list(base.values()), "F3", pub["eps"], pub["c"], pub["ti"])))
    gap = [abs(e - want[r["ride"]]) for r, e in zip(own, err(own, "own", "ride"))]
    gate("F3 rebuilt from the walk's barometer, median gap", med_of(gap), 0.0, 0.25)

    # ascent as a land-surface number: DEM over barometer, raw and filtered
    print("\n  ascent relative to the ride's barometer (all joined rides, medians)")
    for arm in SURVEY + FABDEM:
        rs = [r for r in rows if r["geo"][arm] and r["geo"]["own"]
              and r["geo"]["own"]["hplus"] > 0]
        raw = med_of([r["geo"][arm]["hplus"] / r["geo"]["own"]["hplus"] for r in rs])
        fil = med_of([r["geo"][arm]["tau"][tau][1] / r["geo"]["own"]["tau"][tau][1]
                      for r in rs if r["geo"]["own"]["tau"][tau][1] > 0])
        put(f"A.ascent.{arm}", f"{len(rs)};{raw};{fil}")
        print(f"    {arm:<10} n={len(rs):>4}  raw {to_fixed(raw, 2)}x   "
              f"filtered at {tau:g} m {to_fixed(fil, 2)}x")

    test = [r for r in rows if r["ride"] in test_ids]
    train = [r for r in rows if r["ride"] in train_ids]
    sets = {"survey": (SURVEY, [r for r in test if all(r["geo"][a] for a in ("own",) + SURVEY + FABDEM)]),
            "FABDEM": (FABDEM, [r for r in test if all(r["geo"][a] for a in ("own",) + FABDEM)])}
    for name, (arms, rs) in sets.items():
        put(f"A1.{name}.n", str(len(rs)))
        for tag, _ in INPUTS:
            print(f"\n  A1 {name} footprint, held out, inputs = {tag}")
            e0 = err(rs, "own", tag)
            summary(f"A1.{name}.{tag}.own", rs, e0, "barometer")
            for arm in (arms + FABDEM if name == "survey" else arms):
                e1 = err(rs, arm, tag)
                summary(f"A1.{name}.{tag}.{arm}", rs, e1, arm)
                paired(f"A1.{name}.{tag}.{arm}.vs_own", rs, e0, e1, f"  {arm} minus barometer")
            solo = [r for r in rs if r["ride"] in twinless]
            for arm in ("own",) + arms:
                e2 = err(solo, arm, tag)
                put(f"A1.{name}.{tag}.{arm}.no_twin",
                    f"{len(solo)};{med_of([abs(x) for x in e2])};{med_of(e2)}")
                print(f"      no near-twin: {arm:<10} n={len(solo)} "
                      f"{to_fixed(med_of([abs(x) for x in e2]), 2)} · {to_fixed(med_of(e2), 2)}")

    print("\n  A5 held out, FABDEM footprint, by region (descriptive)")
    for reg, eu in (("Brazil", False), ("Europe", True), ("all", None)):
        rs = [r for r in sets["FABDEM"][1] if eu is None or r["group"].startswith("D6") == eu]
        for tag, _ in INPUTS:
            for arm in ("own", "fab30"):
                e = [abs(x) for x in err(rs, arm, tag)]
                w = [100 * sum(x <= k for x in e) / len(e) for k in (10, 15)]
                put(f"A5.{reg}.{tag}.{arm}", f"{len(e)};{med_of(e)};{w[0]};{w[1]}")
                print(f"    {reg:<7} {tag:<6} {arm:<6} n={len(e)} {to_fixed(med_of(e), 2)}  within "
                      f"10%: {to_fixed(w[0], 1)}, 15%: {to_fixed(w[1], 1)}")

    print("\n  A3 the anomaly screen, published law, all joined rides (descriptive)")
    for arm in ("igc5", "fab30"):
        have = [r for r in rows if r["geo"][arm] and r["geo"]["own"]]
        for lab, rs in (("pass", [r for r in have if num(r["walk"], f"{arm}_n_anom") == 0]),
                        ("fail", [r for r in have if num(r["walk"], f"{arm}_n_anom") > 0])):
            ea, eb = ([abs(x) for x in err(rs, a, "ride")] for a in (arm, "own"))
            put(f"A3.{arm}.{lab}", f"{len(rs)};{med_of(ea)};{quant(ea, 0.95)};"
                                   f"{med_of(eb)};{quant(eb, 0.95)}")
            print(f"    {arm:<8} {lab} n={len(rs):>4}  DEM median {to_fixed(med_of(ea), 2)} "
                  f"p95 {to_fixed(quant(ea, 0.95), 1)}   barometer {to_fixed(med_of(eb), 2)} "
                  f"p95 {to_fixed(quant(eb, 0.95), 1)}")

    print("\n  A4 ascent ratio by hilliness (thirds of the barometer's filtered ascent per km)")
    have = [r for r in rows if r["geo"]["own"] and r["geo"]["fab30"]
            and r["geo"]["own"]["hplus"] > 0 and r["geo"]["own"]["tau"][tau][1] > 0]
    slope = lambda r: 1000 * r["geo"]["own"]["tau"][tau][1] / r["geo"]["own"]["x"]
    v = sorted(map(slope, have))
    cut = (0.0, v[len(v) // 3], v[2 * len(v) // 3], float("inf"))
    for lab, lo, hi in zip(("flat", "middle", "hilly"), cut, cut[1:]):
        rs = [r for r in have if lo <= slope(r) < hi]
        out = [len(rs), med_of([slope(r) for r in rs])]
        for arm in ("igc5", "fab30"):
            g = [(r["geo"][arm], r["geo"]["own"]) for r in rs if r["geo"][arm]]
            out += [len(g), med_of([a["hplus"] / o["hplus"] for a, o in g]),
                    med_of([a["tau"][tau][1] / o["tau"][tau][1] for a, o in g])]
            add = med_of([1000 * (a["hplus"] - o["hplus"]) / o["x"] for a, o in g])
            put(f"A4.{lab}.{arm}.added", str(add))
            print(f"    {lab:<7} {arm:<6} raw ascent added: {to_fixed(add, 1)} m/km")
        put(f"A4.{lab}.ratio", ";".join(map(str, out)))
        print(f"    {lab:<7} n={out[0]}  {to_fixed(out[1], 1)} m/km   survey (n={out[2]}) "
              f"{to_fixed(out[3], 2)} -> {to_fixed(out[4], 2)}   FABDEM {to_fixed(out[6], 2)} "
              f"-> {to_fixed(out[7], 2)}")

    grid = [i / 200 for i in range(-40, 201)]
    for name, (arms, rs) in sets.items():
        tr = [r for r in train if all(r["geo"][a] for a in arms)]
        n_all = len(tr)
        tr = [r for r in tr if all(law(rates(base[r["ride"]]), r["geo"][a], t, e, r["emp"]) > -100
                                   for a in arms for t in E41_TAUS for e in (grid[0], grid[-1]))]
        naive = arms[0]
        l0 = loss(err(tr, naive, "ride"))
        l1 = min(((*loss(err(tr, a, "ride")), a) for a in arms))
        l2 = min(((*loss(err(tr, a, "ride", t, e)), a, t, e)
                  for a in arms for t in E41_TAUS for e in grid))
        take = "L0"
        if l1[0] < l0[0] - l1[1]:
            take = "L1"
        ref = l1 if take == "L1" else l0
        if l2[0] < ref[0] - l2[1]:
            take = "L2"
        print(f"\n  A2 {name}: training rides {len(tr)} of {n_all}")
        print(f"    L0 {naive}: loss {to_fixed(l0[0], 5)} ± {to_fixed(l0[1], 5)}")
        print(f"    L1 {l1[2]}: loss {to_fixed(l1[0], 5)} ± {to_fixed(l1[1], 5)}")
        print(f"    L2 {l2[2]}, tau {l2[3]:g}, eps {to_fixed(l2[4], 3)}: "
              f"loss {to_fixed(l2[0], 5)} ± {to_fixed(l2[1], 5)}   ->  RULE TAKES {take}")
        put(f"A2.{name}", f"{len(tr)};{l0[0]};{l0[1]};{l1[2]};{l1[0]};{l1[1]};"
                          f"{l2[2]};{l2[3]};{l2[4]};{l2[0]};{l2[1]};{take}")
        for tag in ("ride", "pace"):
            e0, e1 = err(rs, l1[2], tag), err(rs, l2[2], tag, l2[3], l2[4])
            summary(f"A2.{name}.{tag}.L1", rs, e0, f"held out, {tag}: L1")
            summary(f"A2.{name}.{tag}.L2", rs, e1, f"held out, {tag}: L2")
            paired(f"A2.{name}.{tag}.L2_vs_L1", rs, e0, e1, "  L2 minus L1")


# ------------------------------------------------------------------ check B

def kappa(n: int) -> float:
    """Mean elongation of a straight segment on a square lattice with n moves,
    headings uniform. Between neighbouring unit moves an angle phi apart, the
    length is (sin(phi - t) + sin t) / sin phi, whose integral is 2 tan(phi/2)."""
    th = sorted(math.atan2(dr, dc) for dr, dc in build_moves(n))
    gaps = [b - a for a, b in zip(th, th[1:] + [th[0] + 2 * math.pi])]
    return sum(math.tan(g / 2) for g in gaps) / math.pi


def check_b(train_ids: set, test_ids: set, base: dict) -> None:
    print("\nCHECK B — the grid configuration")
    rows = read("e73_gridpath.csv")
    pops = {"survey": [r for r in rows if num(r, "pop_igc") == 1],
            "FABDEM": [r for r in rows if num(r, "pop_fab") == 1]}
    ks = {n: kappa(n) for n in NDIRS}
    for name, cfg, want in (("survey", "igc5s30_n16", 3.31), ("FABDEM", "fab30s30_n16", 5.05),
                            ("survey", "igc5s30_n8", 6.57), ("FABDEM", "fab30s30_n8", 8.52)):
        gate(f"Entry 74 {cfg} v2 (n = {len(pops[name])})",
             med_of([abs(num(r, cfg + "_v2")) for r in pops[name]]), want, 0.006)
    for n in NDIRS:
        got = med_of([num(r, f"igc5s10_n{n}_len") for r in pops["survey"]])
        fab = med_of([num(r, f"fab30_n{n}_len") for r in pops["FABDEM"]])
        put(f"B2.kappa.{n}", f"{ks[n]};{got};{fab}")
        print(f"    n = {n:<4} kappa {to_fixed(ks[n], 4)}   matched paths: survey "
              f"{to_fixed(got, 4)}, FABDEM {to_fixed(fab, 4)}")

    def corrected(r: dict, cfg: str, n: int) -> float:
        """E_corr as D%; ef1 - ef2 is the air the climb gate removed."""
        a = num(r, "alpha_kjm") * num(r, cfg + "_x")
        flat = a - (num(r, cfg + "_ef1") - num(r, cfg + "_ef2")) * num(r, "emp") / 100
        return num(r, cfg + "_v2") - 100 * (1 - 1 / ks[n]) * flat / num(r, "emp")

    for name, chains in CHAINS.items():
        keys = [(ch, n, c) for ch in chains for n in NDIRS for c in COSTS
                if any(is_finite(num(r, f"{ch}_n{n}_{c}")) for r in pops[name])]
        pop = [r for r in pops[name]
               if all(is_finite(num(r, f"{ch}_n{n}_{c}")) for ch, n, c in keys)]
        tr = [r for r in pop if r["ride"] in train_ids]
        te = [r for r in pop if r["ride"] in test_ids]
        col = lambda rs, k: [num(r, f"{k[0]}_n{k[1]}_{k[2]}") for r in rs]
        scored = sorted((*loss(col(tr, k)), k) for k in keys)
        best = scored[0]
        near = [s for s in scored if s[0] <= best[0] + best[1]]
        pick = min(near, key=lambda s: (s[2][1], s[0]))
        ch, n, c = pick[2]
        print(f"\n  B1 {name}: {len(tr)} training rides, {len(keys)} candidates")
        for s in scored[:6]:
            print(f"      {'_'.join(map(str, s[2])):<22} {to_fixed(s[0], 5)} ± {to_fixed(s[1], 5)}")
        print(f"      RULE PICKS {ch}, n = {n}, {c}  ({len(near)} within one SE)")
        put(f"B1.{name}.pick", f"{len(tr)};{len(te)};{ch};{n};{c};{pick[0]};{pick[1]};"
                               f"{'_'.join(map(str, best[2]))};{best[0]};{best[1]};{len(near)}")
        dep = ("igc5s10" if name == "survey" else "fab30", 8, "v2")
        e_dep, e_pick = col(te, dep), col(te, pick[2])
        summary(f"B1.{name}.deployed", te, e_dep, "held out: " + "_".join(map(str, dep)))
        summary(f"B1.{name}.selected", te, e_pick, "held out: selected")
        paired(f"B1.{name}.selected_vs_deployed", te, e_dep, e_pick, "  selected minus deployed")
        raw = chains[0]
        for tag, k in (("raw8", (raw, 8, "v2")), ("raw16", (raw, 16, "v2")),
                       ("sel8", (ch, 8, c)), ("sel128", (ch, 128, c)),
                       ("sel16_flat", (ch, 16, "ef2")), ("sel1", (ch, 1, c)),
                       ("sel_f3", (ch, n, "f3")), ("raw16_f3", (raw, 16, "f3")),
                       ("raw1_f3", (raw, 1, "f3"))):
            summary(f"B1.{name}.{tag}", te, col(te, k), "held out: " + "_".join(map(str, k)))
        ref = [r for r in te if r["ride"] in base]
        summary(f"B1.{name}.route_law", ref,
                [base[r["ride"]] for r in ref], "held out: F3 on the ride's barometer")

        sm = "igc5s30" if name == "survey" else "fab30s30"
        for m in (8, 16, 32):                      # B4: the criterion matters, not only the cost
            for c in ("v2", "ef4L"):
                v = col(pop, (sm, m, c))
                l, se = loss(v)
                put(f"B4.{name}.{m}.{c}", f"{len(v)};{med_of([abs(x) for x in v])};{med_of(v)};{l};{se}")
                print(f"    B4 all rides, {sm}, n = {m}, {c:<4}: n={len(v)} "
                      f"{to_fixed(med_of([abs(x) for x in v]), 2)} ({to_fixed(med_of(v), 2)})  "
                      f"loss {to_fixed(l, 5)} ± {to_fixed(se, 5)}")
        for m in (8, 16, 32):
            v = [med_of([abs(x) for x in col(te, (sm, m, c))]) for c in COSTS]
            put(f"B3.{name}.{m}", ";".join(map(str, v)))
            print(f"    B3 held out, {sm}, n = {m}: "
                  + ", ".join(f"{c} {to_fixed(x, 2)}" for c, x in zip(COSTS, v)))
        for m in (8, 16):
            cfg = f"{sm}_n{m}"
            e0, e1 = [num(r, cfg + "_v2") for r in te], [corrected(r, cfg, m) for r in te]
            summary(f"B2.{name}.{m}.plain", te, e0, f"held out: {cfg} v2")
            summary(f"B2.{name}.{m}.kappa", te, e1, f"held out: {cfg} v2, distance / kappa")
            paired(f"B2.{name}.{m}.change", te, e0, e1, "  corrected minus plain")
            if m == 8:
                paired(f"B2.{name}.8k_vs_16", te, [num(r, f"{sm}_n16_v2") for r in te], e1,
                       "  corrected n = 8 minus plain n = 16")


# ------------------------------------------------------------------ check C

def check_c(rows: list[dict], test: list[dict], pub: dict) -> None:
    print("\nCHECK C — piece 1's descriptive numbers")
    share = {"rolling": [], "air": [], "height": []}
    for r in rows:
        k = f"f3t{pub['ti']}_"
        up, back = r[k + "climb"], pub["eps"] * r[k + "recov1"]      # recov1 is negative
        e = r[k + "roll"] + r[k + "aero"] + up + back
        if e > 0:
            for n, v in (("rolling", r[k + "roll"]), ("air", r[k + "aero"]), ("height", up + back)):
                share[n].append(100 * v / e)
    for n, v in share.items():
        put(f"C.share.{n}", f"{len(v)};{med_of(v)}")
    s = [sum(rates(r)[:2]) / rates(r)[2] for r in rows]
    put("C.s_star", f"{med_of(s)};{med_of([1 / x for x in s])}")
    e = [abs(x) for x in pct(test, "F3", pub["eps"], pub["c"], pub["ti"])]
    put("C.within", ";".join(str(100 * sum(x <= k for x in e) / len(e)) for k in (5, 10)))
    for k, v in OUT[-5:]:
        print(f"    {k:<16} " + ", ".join(to_fixed(float(x), 4) for x in v.split(";")))


def main() -> None:
    rows = load("")
    train, test = split(rows)
    pub = published("")
    tau = 6.0
    print(f"published law: {pub['form']}, eps {pub['eps']}, {len(train)} training / "
          f"{len(test)} held-out rides")
    e = pct(test, "F3", pub["eps"], pub["c"], pub["ti"])
    gate("paper 1, F3 held out", med_of([abs(x) for x in e]), 3.24, 0.006)
    gs = [[abs(x) for r, x in zip(test, e) if r["group"] == g] for g in GROUPS]
    ref, got = _boot_ref([g for g in gs if g], SEED, 400), boot_ci_strat([g for g in gs if g], SEED, 400)
    gate("vectorised bootstrap against the program's own", max(abs(a - b) for a, b in zip(ref, got)), 0.0, 1e-9)
    ptrain, ptest = split(load(".p1pace"))
    gate("Entry 76, F3 held out under pace",
         med_of([abs(x) for x in pct(ptest, "F3", pub["eps"], pub["c"], pub["ti"])]), 7.51, 0.006)
    twinless = {t["ride"] for t in test if not has_twin(t, train)}
    tr, te = {r["ride"] for r in train}, {r["ride"] for r in test}
    check_a(tr, te, pub, tau, twinless)
    check_b(tr, te, {r["ride"]: x for r, x in zip(test, e)})
    check_c(rows, test, pub)
    with open(os.path.join(RESULTS, "gm27_checks.csv"), "w", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(("key", "value"))
        w.writerows(OUT)
    print(f"\nwrote gm27_checks.csv ({len(OUT)} keys)")


if __name__ == "__main__":
    main()
