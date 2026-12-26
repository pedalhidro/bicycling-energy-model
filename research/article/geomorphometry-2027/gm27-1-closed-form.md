---
title: "Cycling energy in closed form, 1: derivation and test on measured rides"
author: "Danilo Lessa Bernardineli"
affiliation: "Dynamical Systems Group; Pedal Hidrográfico, São Paulo, Brazil"
---

**Abstract.** The pedalling energy of a route is usually computed by simulating the ride. We derive a closed form for it from the equation of motion. It needs the distance, the ascent, the descent, the distance spent climbing, and the physical constants of rider and bicycle. Two numbers are calibrated: $\varepsilon$, the share of a descent's potential energy that is returned to the rider, and $\tau$, a height threshold that filters out small relief. On 1,734 rides with power meters, calibration gives $\varepsilon = 0.29$ and $\tau = 6$ m. On 305 rides kept aside, the median error is 3.24% and the median bias +0.07%. A forward simulation with the same constants reaches 3.19%. For energy, ascent should be measured above a height threshold, and $\varepsilon$ has a meaning only together with that threshold.

**Keywords:** cumulative ascent, elevation filtering, scale, cycling, energy

# 1 Introduction

Rules that add ascent to distance go back to Naismith's for walkers [1], and route planners still rest on them. Ascent is a delicate quantity to rest on: it grows as the profile is sampled more finely, and the terrain sets no limit to the growth [2]. Cycling physics instead integrates the rider's equation of motion along the profile [3–5], which requires a record of power that exists only after the ride.

We ask whether a formula in route totals can match the simulation, which ascent it should use, and whether its calibrated numbers hold for other riders and landscapes. Part 2 applies the formula to digital elevation models and to rides not yet ridden. Part 3 turns it into an edge cost for raster terrain.

# 2 Derivation

Let $P$ be pedal power, $v$ speed, $m$ the mass of rider and bicycle, $\theta$ the slope angle and $k$ the drivetrain efficiency. Along the road,

$$m v \frac{dv}{ds} = \frac{kP}{v} - C_{\mathrm{rr}} m g \cos\theta - D - m g \sin\theta - F_b , \quad (1)$$

where $D = \rho C_d A v^2 / 2$ is air drag and $F_b$ the brake force. Integrating over a route of horizontal length $x$, ascent $h_+$ and descent $h_-$ gives an exact ledger,

$$k E = C_{\mathrm{rr}} m g\, x + W_{\mathrm{air}} + m g (h_+ - h_-) + W_b + \Delta K . \quad (2)$$

Over a ride that starts and ends at rest, the kinetic term $\Delta K$ is zero. The work of the brakes, $W_b$, is height that was climbed and not returned.

**Distance and height.** Let $v_f$ be the rider's speed on flat ground. Riding everywhere at $v_f$ costs $\alpha x$, with $\alpha = \alpha_r + \alpha_a$, $\alpha_r = C_{\mathrm{rr}} m g / k$ and $\alpha_a = \rho C_d A v_f^2 / 2k$. Lifting costs $\beta h_+$, with $\beta = m g / k$.

**Descents.** Take a descent of length $x_i$ and drop $h_i$, and let $\varepsilon_i$ be the share of its potential energy lost neither to the brakes nor to air drag beyond the flat bill. By (2), the legs spend $e_i = \alpha x_i - \varepsilon_i \beta h_i$, so a power meter measures $\varepsilon_i$. The mean of the $\varepsilon_i$ weighted by drop is the one number $\varepsilon$ that makes the sum over descents exact:

$$E = \alpha x + \beta (h_+ - \varepsilon h_-) . \quad (3)$$

Legs cannot return energy, so $e_i \geq 0$ and

$$\varepsilon_i \leq \min(1,\ s_* / s_i), \quad s_* = \alpha / \beta , \quad (4)$$

where $s_i$ is the grade of the descent. At $s_*$, which is 2.3% in the median ride, gravity pays the flat bill exactly. Steeper descents return a smaller share.

**Climbs.** Climbing speeds are far below $v_f$ and drag grows with the square of speed. We drop air drag on grades of 2% or more and charge $\alpha_a$ only on the remaining distance $x_f$ (Fig. 1a).

![**Figure 1.** Schematic. (a) What the law charges and refunds along a route. (b) The threshold filter: its output stays within $\tau$ of the profile and moves only when it must.](fig-gm27-0.png)

**Small relief.** Kinetic energy is worth a height $v^2/2g$, which is 2.5 to 6.3 m at 25 to 40 km/h, so a low roller can be crossed on momentum. Noise in the elevation record is not climbed at all. Both enlarge $h_+$ without costing energy. We therefore pass the profile through a deadband filter, whose output moves only when the input departs from it by more than $\tau$ (Fig. 1b). It erases swings smaller than $2\tau$ and shortens larger ones by $2\tau$. Among all profiles within $\tau$ of the original, its output has the least ascent. Being set in metres of height, $\tau$ involves no horizontal scale. With filtered totals $\tilde h_\pm$ the law is

$$E = \alpha_r x + \alpha_a x_f + \beta (\tilde h_+ - \varepsilon \tilde h_-) . \quad (5)$$

We compare four forms: F1 is (3); F2 adds the climb correction; F3 is (5); and F4 replaces the filter by a rate, $\tilde h_\pm \approx h_\pm - c x$, so that unfiltered totals suffice. The algebra from (1) to (5) and the least-ascent property were checked with the Lean 4 proof assistant.

# 3 Data and calibration

The data are 2,039 rides of at least 20 km by seven riders with power meters: 1,296 by three riders based in São Paulo, one of them the author, and 743 by four European riders from an open data set [6]. The median ride has 52 km and 473 m of ascent. Measured energy is the time integral of pedal power. Elevation is the bicycle computer's own record, normally barometric; such devices agree with one another on ascent to a few per cent [7].

Mass, $C_{\mathrm{rr}}$ and $C_d A$ are inverted from each ride's own steady climbs and flats, and $v_f$ follows from its power on flat ground. Where a ride has no suitable section, the rider's median is used, as happens for $C_{\mathrm{rr}}$ on 77% of rides. Wind is set to zero. The test therefore asks whether the formula closes the energy balance of a ride whose constants are known. It is not a forecast.

We set aside 15% of the rides of each data set before any fitting. On the other 1,734 we fitted each form by minimising the mean $|\ln(\hat E / E)|$ and chose among the forms by five-fold cross-validation, repeated four times. The reference is a forward simulation of (1) with the same constants and nothing fitted. We report the median of $|\Delta|$ (error) and of $\Delta$ (bias), where $\Delta = (\hat E - E)/E$, with 95% bootstrap intervals stratified by rider.

# 4 Results

**The formula matches the simulation.** F3 has the lowest cross-validation loss, and no other form lies within one standard error of it (Table 1). On the held-out rides its error is 3.24%, and 72% of rides fall within 5%. It is closer than the simulation on 153 rides of 305, a tie. F1, which charges climbs for air at the flat speed, over-predicts by 1.5%; dropping that charge removes the bias. F4 has the lowest held-out error, but the intervals of F2, F3 and F4 overlap.

| Form | $\varepsilon$ | CV loss × 100 | Error, % | Bias, % |
|:-----|:--|:-------|:---------|--:|
| F1 | 0.68 | 7.11 ± 0.19 | 4.03 [3.58, 4.70] | +1.46 |
| F2 | 0.46 | 6.31 ± 0.19 | 3.21 [2.57, 3.78] | +0.14 |
| **F3** | 0.29 | **5.41 ± 0.18** | 3.24 [2.75, 3.50] | +0.07 |
| F4 | 0.41 | 6.29 ± 0.20 | 2.86 [2.58, 3.39] | −0.40 |
| Simulation | – | – | 3.19 [2.73, 3.74] | −0.10 |

: **Table 1.** Cross-validation (CV) loss on 1,734 rides, and error and bias on 305 held-out rides. F3 has $\tau = 6$ m; F4 has $c = 1.1$ m/km.

**The threshold matters, and it is tied to $\varepsilon$.** With $\varepsilon$ refitted each time, the training loss falls by 14% as $\tau$ goes from 0 to 6 m (Fig. 2a) and changes by less than 1% between 4 and 8 m. Along the same curve $\varepsilon$ falls from 0.46 to 0.24. A recovery fraction quoted without its elevation filter cannot be reused.

![**Figure 2.** (a) Training loss of F3 against the threshold, with $\varepsilon$ refitted at each point. (b) Share of the 305 held-out rides below a given absolute error.](fig-gm27-1.png)

**$\varepsilon$ transfers between riders and shifts between landscapes.** Fitting it on one rider and applying it to the others costs a median of 0.05 percentage points [0.03, 0.08]. The São Paulo rides alone want 0.24 and the European rides 0.37. Using the regional value lowers the held-out error from 3.67 to 2.85% and from 2.65 to 1.73%.

**Drag area and mass matter most.** In the median ride, F3 assigns 51% of the energy to air, 33% to rolling and 16% to net height. When the four constants a user must supply vary over the ranges found across the rides, drag area and mass dominate the variance of the error, with total Sobol indices of 0.55 and 0.46. The index is 0.14 for $C_{\mathrm{rr}}$ and 0.07 for $\varepsilon$.

# 5 Discussion

A formula with two calibrated numbers does as well as the simulation it was derived to replace. Apart from the constants of rider and bicycle, its inputs are land-surface quantities, provided that ascent is defined by a height threshold. The threshold bounds the growth of ascent with resolution, and its value was set by measured energy. This matters because height is expensive: in the median ride, a metre of ascent costs as much as 43 m of flat road, the inverse of $s_*$.

F4 is the version for use by hand, or when only unfiltered totals are known. It takes 1.1 m per kilometre off both ascent and descent, a rate fitted to barometric records and valid only for them, and uses $\varepsilon = 0.41$. The two pairs of constants cannot be mixed: $\varepsilon$ was fitted together with $\tau$ in F3 and with $c$ in F4.

The fitted $\tau$ should not be read as a constant of the terrain. It erases swings of up to 12 m, more than momentum explains, and barometer drift measured within the rides does not predict where it helps. Part of it is an empirical allowance.

Three limits apply. There are only seven riders. Of the held-out rides, 82% have a training ride by the same rider with nearly the same distance and ascent, so new routes may be harder. And the constants come from the ride being scored. Part 2 removes that advantage and the barometer.

::: {custom-style="Small"}
**Data and code.** Code, proofs and aggregate results: github.com/pedalhidro/bicycling-energy-model. The European rides are open [6]; the São Paulo tracks are private. An AI system assisted with the analysis code and the drafting.
:::

# References

::: {custom-style="Reference"}
[1] Naismith WW (1892) Cruach Ardran, Stobinian, and Ben More. *Scott Mt Club J* 2:135–136.

[2] Rapaport DC (2011) Evaluating cumulative ascent: mountain biking meets Mandelbrot. *Int J Mod Phys C* 22:209–217.

[3] di Prampero PE, Cortili G, Mognoni P, Saibene F (1979) Equation of motion of a cyclist. *J Appl Physiol* 47:201–206.

[4] Martin JC, Milliken DL, Cobb JE, McFadden KL, Coggan AR (1998) Validation of a mathematical model for road cycling power. *J Appl Biomech* 14:276–291.

[5] Dahmen T, Byshko R, Saupe D, Röder M, Mantler S (2011) Validation of a model and a simulator for road cycling on real tracks. *Sports Eng* 14:95–110.

[6] scikit-cycling, power regression data set. Zenodo, doi:10.5281/zenodo.1202440 (CC BY 4.0).

[7] Menaspà P, Impellizzeri FM, Haakonssen EC, Martin DT, Abbiss CR (2014) Consistency of commercial devices for measuring elevation gain. *Int J Sports Physiol Perform* 9:884–886.
:::
