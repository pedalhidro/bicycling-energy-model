---
title: "Cycling energy in closed form, 2: planning on elevation models"
author: "Danilo Lessa Bernardineli"
affiliation: "Dynamical Systems Group; Pedal Hidrográfico, São Paulo, Brazil"
---

**Abstract.** A formula tested on recorded rides uses two things that a planner lacks: elevation measured on the road, and the rider's condition on the day. We take both away on 1,834 recorded rides and leave the formula and its two calibrated constants unchanged. Elevation now comes from a 5 m aerial survey or from the global 30 m FABDEM. The raw ascent of these models is 0.94 to 1.84 times the barometer's; above the formula's 6 m height threshold it is 1.04 to 1.09 times. On held-out rides, swapping the barometer for FABDEM, read every 30 m, adds 0.24 percentage points of error to the typical ride. Replacing the constants and power of the day by the rider's usual ones raises the median error from 3.2 to 7.2%. With both changes it is 7.9%. The rider, not the terrain model, now limits the forecast.

**Keywords:** digital elevation model, FABDEM, cumulative ascent, elevation filtering, route planning

# 1 Introduction

Part 1 derives a closed form for the pedalling energy of a route and finds that it reproduces measured energy to 3.24% (median) on 305 rides not used in its calibration. That test borrows from each ride its barometric profile and the physical constants inferred from its own power record. Someone planning a ride has a line on a map, a digital elevation model (DEM), and at best the rider's history.

The DEM is the expected weak point. Ascent has no scale-free value [1], and ascent read from a DEM depends on its resolution [2] and on whether it describes bare ground or the surface over trees and buildings [3, 4]. We measure what this does to an energy forecast, compare it with the cost of not knowing the rider's day, and test whether the formula should be recalibrated for each elevation source.

# 2 Formula and test design

The formula of part 1 is

$$E = \alpha_r x + \alpha_a x_f + \beta (\tilde h_+ - \varepsilon \tilde h_-) , \quad (1)$$

with $x$ the distance, $x_f$ the distance outside climbs of 2% or more, and $\tilde h_\pm$ the ascent and descent left by a deadband filter of threshold $\tau$. The rates $\alpha_r$ (rolling), $\alpha_a$ (air at the flat speed) and $\beta$ (weight) follow from mass, rolling resistance, drag area and power on the flat. We keep $\varepsilon = 0.294$ and $\tau = 6$ m as calibrated on barometric profiles.

**Elevation.** Heights are interpolated bilinearly along the recorded track. The *survey* is the 5 m photogrammetric terrain model of São Paulo state (IGC-SP, 2010), read every 5 m, read every 30 m, or read every 5 m and smoothed along the track with a Gaussian of $\sigma = 10$ or 30 m. *FABDEM* V1-2 is the 30 m Copernicus model with forests and buildings removed [4], read every 5 or 30 m. After quality checks on tracks and heights, 1,834 of the 2,039 rides remain, of which the survey covers 1,035.

**Rider.** Each ride is scored with three sets of inputs: *own*, its own inferred constants and power, as in part 1; *usual constants*, the medians of mass, rolling resistance and drag area over the rider's training rides; and *usual constants and power*, where the powers are such medians too. The last set takes nothing from the ride but the geometry of its track.

**Scoring.** We keep the split of part 1 and report held-out rides only: 279 with FABDEM, in Brazil and Europe, and the 160 of them that every source covers. Error is the median of $|\Delta|$ and bias the median of $\Delta$, with $\Delta = (\hat E - E)/E$ and 95% bootstrap intervals stratified by rider. The comparisons in Fig. 1b and Table 3 and the recalibration rule were committed to version control before the first run. Later corrections and additions, among them Table 2, are listed in the code.

# 3 Results

**A height threshold makes the sources agree.** Read raw, median ascent is 1.29 times the barometer's for the survey, and for FABDEM (1,825 rides) 1.54 times at 30 m steps and 1.84 times at 5 m steps. Smoothing the survey at 30 m overshoots, to 0.94. After the 6 m filter all six variants lie between 1.04 and 1.09 (Fig. 1a, Table 1). A threshold of 2 or 3 m already does most of this work.

| Heights from | Raw | Filt. | Own | Usual |
|:-----------|:---|:---|:-----|:-----|
| Barometer | 1 | 1 | 3.6 (−1.5) | 8.1 (+0.7) |
| Survey, every 5 m | 1.29 | 1.09 | 3.4 (−0.8) | 8.1 (+1.0) |
| … $\sigma = 10$ m | 1.11 | 1.07 | 3.0 (−1.2) | 8.0 (+0.9) |
| … $\sigma = 30$ m | 0.94 | 1.04 | 3.1 (−1.6) | 7.9 (−0.4) |
| Survey, every 30 m | 1.11 | 1.08 | 3.0 (−1.1) | 7.9 (+0.8) |
| FABDEM, every 5 m | 1.84 | 1.08 | 3.5 (−0.3) | 9.0 (+1.4) |
| FABDEM, every 30 m | 1.54 | 1.07 | 3.8 (−1.0) | 8.8 (+0.9) |

: **Table 1.** Ascent over the barometer's, raw and after the 6 m filter (medians over all rides covered), and energy error with bias in brackets (%) on the 160 common held-out rides, for a ride's own inputs and for the usual constants and power.

FABDEM adds between 5 and 8 m of ascent to every kilometre, on flat and hilly routes alike, so its noise weighs most where the real relief is small: raw ascent is 2.28 times the barometer's in the flattest third of the rides and 1.33 times in the hilliest. The filter removes this dependence on terrain almost entirely (Table 2).

| Rides | Ascent, m/km | Survey | FABDEM |
|:------|:------|:------|:------|
| Flattest third | 2.5 | 1.38 → 1.07 | 2.28 → 1.07 |
| Middle third | 6.1 | 1.23 → 1.09 | 1.62 → 1.08 |
| Hilliest third | 11.7 | 1.22 → 1.10 | 1.33 → 1.06 |

: **Table 2.** Ascent over the barometer's, before → after the 6 m filter, by hilliness (median filtered barometric ascent per km). Survey every 5 m, FABDEM every 30 m.

![**Figure 1.** (a) Median ratio of DEM to barometric ascent on the 1,035 rides that every source covers. (b) Error on their 160 held-out rides by elevation source and rider inputs, with 95% intervals.](fig-gm27-2.png)

**The rider costs more than the map.** With a ride's own inputs, FABDEM adds 0.24 points of error to the typical ride when read every 30 m (Table 3) and 0.36 points when read every 5 m. With the usual constants and power, the difference between FABDEM and the barometer is 0.10 points and its interval includes zero. The rider's inputs weigh far more: the usual constants raise the barometric error from 3.19 to 4.50%, and the usual power raises it to 7.24%.

| Rider inputs | Barometer | FABDEM | Change per ride |
|:--------|:-----|:-----|:-----|
| Own | 3.19 | 3.65 | +0.24 [0.10, 0.50] |
| Usual constants | 4.50 | 4.92 | +0.05 [−0.08, 0.25] |
| … and power | 7.24 | 7.89 | +0.10 [−0.04, 0.35] |

: **Table 3.** Error (%) on the 279 held-out rides with the barometer and with FABDEM read every 30 m, and the median change in $|\Delta|$ from one to the other (points).

A plan made with FABDEM and the rider's history thus has a median error of 7.9% [7.0, 8.7] and a bias of +1.2%; 63% of rides fall within 10% and 80% within 15%. On the 45 rides unlike any training ride of the same rider in distance and ascent, the error is 7.7%, against 6.6% with the barometer. Regions differ more than elevation sources do. The planning error with FABDEM is 9.2% for the riders based in São Paulo and 5.6% for the European ones; with the barometer it is 8.3 and 5.7%.

**A finer model of the ride does not help.** The forward simulation of part 1 loses as much. With the barometer, its error on all 305 held-out rides goes from 3.19% with own inputs to 4.04% with the usual constants and 7.72% with the usual power; the formula goes from 3.24 to 4.56 and 7.51%. What is missing is information about the day, and no model of the ride can supply it.

**The survey is not a better instrument than the barometer,** although it comes out slightly closer (Table 1). With barometric input, the formula under-predicts these 160 rides by 1.5%, because their landscape asks for a smaller $\varepsilon$ than the global one (part 1). The survey's extra ascent hides part of that bias.

**The case for recalibration is weak.** On the training rides of each source we compared three levels: the formula as it is, on heights read every 5 m; the best sampling or smoothing; and that choice with $\tau$ and $\varepsilon$ refitted. A level was adopted only if it lowered the training loss of part 1 by more than one standard error. For the survey the rule adopts reading every 30 m and leaves the formula alone. For FABDEM it also adopts $\varepsilon = 0.36$ with $\tau = 6$ m. The held-out rides do not settle that step. The median error falls from 3.65 to 2.98%, but the refitted version is closer on only 148 of 277 rides ($p = 0.28$), and on 145 of 277 with the usual constants and power ($p = 0.47$). We set the rule aside here and keep the published constants.

**Local artefacts matter more than average noise.** On 121 rides the survey contains a jump of more than 10 m within 5 m of track. Their median error is 5.3%, against 2.5% on the other rides, and one in twenty is wrong by more than 43%. The barometer also does worse on these rides (4.6 against 2.7%), so not all of it is the map's doing.

# 4 Discussion

The practical recipe is short: read the DEM about every 30 m, apply the 6 m threshold, use the rider's usual constants and power, and expect an error near 8%. The two calibrated constants can stay as they are. This differs from the usual treatment of DEM ascent, which looks for the right resolution or smoothing window. A window acts on horizontal scale, and the same window can remove real relief from one model and leave noise in another. A height threshold acts on what energy responds to, and one value served two models whose raw ascents differ by up to a factor of 1.4.

Better maps would improve these forecasts little. A better guess of the rider's effort would improve them more, by up to three points. For the same reason, two routes compared for the same rider on the same day should come out better than either forecast, since the unknown effort is common to both. We have not tested this.

The test has limits. Heights were read along recorded tracks; a line drawn on a road network adds its own position errors, and bridges and tunnels were not treated. Wind is ignored. Riders without a power history need assumed constants, which this test does not cover. Seven riders and two regions support the numbers.

::: {custom-style="Small"}
**Data and code.** Code, with the registered checks: github.com/pedalhidro/bicycling-energy-model. Tracks are private, except the European ones (doi:10.5281/zenodo.1202440). An AI system assisted with the analysis code and the drafting.
:::

# References

::: {custom-style="Reference"}
[1] Rapaport DC (2011) Evaluating cumulative ascent: mountain biking meets Mandelbrot. *Int J Mod Phys C* 22:209–217.

[2] Sánchez R, Egli P, Besomi M, Truffello R (2024) Assessing the impact of digital elevation model resolution on elevation gain estimations in trail running. *Proc. ICECET 2024*. doi:10.1109/icecet61485.2024.10698606.

[3] Guth PL et al. (2021) Digital elevation models: terminology and definitions. *Remote Sens* 13:3581.

[4] Hawker L et al. (2022) A 30 m global map of elevation with forests and buildings removed. *Environ Res Lett* 17:024016.
:::
