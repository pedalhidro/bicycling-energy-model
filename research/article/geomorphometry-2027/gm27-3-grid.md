---
title: "Cycling energy in closed form, 3: an edge cost for raster terrain"
author: "Danilo Lessa Bernardineli"
affiliation: "Dynamical Systems Group; Pedal Hidrográfico, São Paulo, Brazil"
---

**Abstract.** Least-cost paths over terrain need a cost for each edge of a grid, and the energy that such costs predict is rarely compared with measured energy. We turn a closed form for cycling energy into an edge cost and price recorded rides with it, after quantising each onto the lattice of an elevation model with 4 to 128 move directions. On raw maps with the usual eight directions, the median error is 38% (5 m survey) and 52% (30 m FABDEM). Smoothing, more directions and a noise correction bring it to 3.7 and 3.9% on held-out rides. The formula applied to the barometric profile gives 3.6 and 3.2%. We also give the mean elongation of lattice paths in closed form. Dividing the distance charge by it cuts the error of a smoothed eight-direction grid from 7.1 to 4.3% and from 8.4 to 5.6%, at no computing cost.

**Keywords:** least-cost path, edge cost, metrication error, digital elevation model, smoothing, cycling

# 1 Introduction

Accumulated-cost surfaces and least-cost paths rest on a cost for moving between neighbouring cells. Two of their errors are well known. A path restricted to a few directions is longer than the line it follows [1–3], and elevation noise appears as climbing. For costs that stand for work or effort [4, 5], the size of these errors in physical units is seldom known, because the energy of a real traverse is rarely measured.

Cyclists with power meters measure it. Part 1 of this series derived a formula for the energy of a route and tested it on such rides; part 2 applied it to elevation models. Here we derive an edge cost from the formula, calibrate the grid it runs on, and score it on rides that took no part in the calibration.

# 2 From a route formula to an edge cost

The formula of part 1 is $E = \alpha_r x + \alpha_a x_f + \beta(\tilde h_+ - \varepsilon \tilde h_-)$, with $x$ the distance, $x_f$ the distance outside climbs of 2% or more, $\tilde h_\pm$ the ascent and descent above a height threshold, $\alpha_r$, $\alpha_a$ and $\beta$ the rates for rolling, air and weight, and $\varepsilon$ the share of descent energy returned. It does not split into edges as it stands: the threshold filter needs the whole profile, and the refund makes steep descents negative.

The equation of motion supplies the starting point. For an edge of length $\Delta x$ and rise $\Delta h$, ridden no slower than the flat reference speed and entered and left at equal speed, the legs deliver at least

$$e_{\min} = \max(0,\ \alpha \Delta x + \beta \Delta h), \quad \alpha = \alpha_r + \alpha_a , \quad (1)$$

with equality for a rider who holds the reference speed without braking and stops pedalling where gravity pays the whole flat bill. On a descent of grade $s$ this refunds a share $\min(1, s_*/s)$ of the drop, with $s_* = \alpha/\beta \approx 2\%$. Real riders recover less. We calibrated two versions.

**Cost G** (grade-dependent refund) lowers that share by a constant, $\varepsilon(s) = \max(0, \min(1, s_*/s) - \varepsilon_0)$ with $\varepsilon_0 = 0.13$. Climbs of 2% or more cost $\alpha_r \Delta x + \beta \Delta h$, gentler ones $\alpha \Delta x + \beta \Delta h$, and descents $\alpha \Delta x - \varepsilon(s) \beta |\Delta h|$.

**Cost N** (noise-corrected) keeps one refund, $\varepsilon = 0.41$, and replaces the threshold filter by a rate. In every edge $|\Delta h|$ becomes $\max(0, |\Delta h| - c \Delta x)$, and negative costs are set to zero. The rate $c$ belongs to the map. It is the ascent that a 2 m threshold removes per unit of distance, and each ride is scored with the median over the rides of the other riders of its region: about 2.6 m/km for the smoothed survey, and 3.6 (São Paulo riders) and 3.0 m/km (European riders) for smoothed FABDEM.

Both costs are non-negative. That is convenient but not required: $\beta h$ is a potential, so subtracting $\beta \Delta h$ from every edge changes no shortest path and leaves the unfloored cost non-negative for any $\varepsilon \leq 1$ [6].

# 3 The metrication constant

On a square lattice with $n$ moves, a straight line is replaced by steps along the two nearest moves. If the moves are an angle $\varphi$ apart, a unit line at angle $t$ from the first takes a path of length $(\sin(\varphi - t) + \sin t)/\sin\varphi$, whose integral over the sector is $2\tan(\varphi/2)$. Averaging over all headings gives the mean elongation

$$\kappa_n = \frac{1}{\pi} \sum_i \tan\frac{\varphi_i}{2} , \quad (2)$$

where $\varphi_i$ are the angles between neighbouring moves. It gives $4/\pi$ for $n = 4$ and falls quickly (Table 1). Elongation adds distance and leaves the height difference between the ends unchanged. So we divide only the distance charge, $\alpha_r x + \alpha_a x_f$, by $\kappa_n$. Edges of cost G stay non-negative as long as $\varepsilon_0 > 1 - 1/\kappa_n$, which holds for $n \geq 8$.

| Directions $n$ | 4 | 8 | 16 | 32 |
|:------|:---|:---|:---|:---|
| $\kappa_n$, eq. (2) | 1.273 | 1.055 | 1.014 | 1.005 |
| Paths on the survey | 1.274 | 1.054 | 1.010 | 1.002 |
| Paths on FABDEM | 1.237 | 1.043 | 1.001 | 0.994 |

: **Table 1.** Mean elongation of lattice paths, and the median length of quantised rides relative to their tracks (section 4).

# 4 Calibration and test on ridden paths

A deterministic walker follows each recorded track on the lattice of the elevation model and picks one of $n$ moves at each step ($n = 4$, 8, …, 128). Heights are read along the resulting path and the edge costs summed. No route is optimised, so the comparison with measured energy isolates the grid. The physical constants are those inferred from each ride, as in part 1.

There are 1,034 rides on the 5 m survey of São Paulo state (IGC-SP, 2010) and 1,844 on the global 30 m FABDEM [7]. Maps are used raw or smoothed with a Gaussian of $\sigma = 10$ or 30 m along the path, which at 10 m reproduces smoothing the raster itself to 1.1% of ascent.

We chose the smoothing, the number of directions and the cost, among seven, on training rides only: 873 rides and 133 configurations for the survey, 1,568 and 84 for FABDEM. The rule takes the fewest directions among configurations within one standard error of the lowest loss. The choice was then scored once on the 161 and 276 rides held out in part 1. We report the median of $|\Delta|$ (error) and of $\Delta$ (bias), with $\Delta = (\hat E - E)/E$.

# 5 Results

**The same grid is chosen on both maps:** smoothing at $\sigma = 30$ m, $n = 32$ and cost N. Its held-out error is 3.7% [2.9, 4.6] on the survey and 3.9% [3.3, 4.9] on FABDEM (Table 2).

| Configuration | Survey | FABDEM |
|:-----------------|:------|:------|
| Raw, $n = 8$, G | 37.8 (+37.8) | 52.0 (+52.0) |
| Raw, $n = 128$, G | 10.0 (+10.0) | 30.3 (+30.3) |
| Smoothed, $n = 8$, G | 7.1 (+7.1) | 8.4 (+8.3) |
| Same, distance ÷ $\kappa_8$ | 4.3 (+2.3) | 5.6 (+4.2) |
| Smoothed, $n = 16$, G | 4.3 (+3.3) | 5.2 (+3.4) |
| **Smoothed, $n = 32$, N** | **3.7 (+2.7)** | **3.9 (+2.3)** |
| Formula on the barometer | 3.6 (−1.5) | 3.2 (+0.1) |

: **Table 2.** Error, with bias in brackets (%), on held-out rides: 161 on the survey and 276 on FABDEM. Smoothed: $\sigma = 30$ m.

**Noise comes first.** On raw maps, directions alone do not help enough: with 128 of them the error is still 10% on the survey and 30% on FABDEM (Fig. 1). Every cell-scale step is charged as a climb and only partly refunded.

![**Figure 1.** Held-out error against the number of move directions. Curves for raw and smoothed maps use cost G, the third divides its distance charge by $\kappa_n$, and the fourth uses cost N. Raw maps with $n = 4$ exceed 120%.](fig-gm27-3.png)

**On smoothed maps, the direction error is elongation.** On the survey, quantised paths are longer than the tracks by $\kappa_n$ to within 0.005 (Table 1). Dividing by $\kappa_8$ lowers the error on 136 of 161 rides, and the result beats plain $n = 16$ on 108. Corrected errors hardly depend on $n$: they stay between 3.9 and 4.3% from 4 to 128 directions. On FABDEM the lattice is as coarse as many bends, paths cut corners, and elongation falls short of $\kappa_n$. The correction still helps there (5.6 against 8.4%), but $n = 16$ remains better by 0.3 points per ride.

**The cost still matters on a good grid.** With smoothing and $n = 32$, the errors of the seven costs run from 3.7 to 10.1% on the survey and from 3.9 to 11.6% on FABDEM. Charging air on climbs at the flat speed is a tempting simplification and a poor one. With a constant refund and no noise correction it gives 8.1 and 11.6%, against 4.8 and 5.2% when climbs carry no air charge.

**A bias of 2 to 3% remains.** Momentum is a likely cause: an edge cannot see that a rider enters a hollow fast and leaves it on speed gained inside. Refining the mesh never lowers a sum of costs (1), so a finer grid cannot remove this charge. On barometric profiles cut into 30 m edges, refunding the kinetic head in each valley moves the bias of cost G from +1.3 to −0.1%. The refund depends on successive edges, so a search would have to carry it as an extra state.

**A chosen path can be priced again.** Once the whole path is known, the route formula applies, with its height threshold in place of smoothing. On the raw 16-direction paths, which cost G misprices by 15 and 38%, it gives 3.3% on the survey and 4.4% on FABDEM.

# 6 Discussion

Three rules follow for energy costs on rasters. Smooth the map at about 30 m before anything else. Use 16 directions or more, or keep eight and divide the distance charge by 1.055. Measure the noise rate of the map in use and take it off each climb and descent. With 32 directions and that correction, a sum over cells comes within a point of the formula applied to the rider's barometric profile. Report the energy of the final route from the route formula.

The main limit is that only ridden paths were scored. A search looks for low costs and therefore favours paths on which the cost errs low [8]. Accuracy on ridden paths does not show that competing routes are ranked correctly, which needs rides on alternative routes between the same places. Bridges and tunnels were left as the maps show them. The physical constants came from the rides themselves; part 2 measures what is lost without them. Equation (2) assumes evenly spread headings, a fair assumption for long rides and a poor one for a single straight road.

::: {custom-style="Small"}
**Data and code.** Code, with the registered checks: github.com/pedalhidro/bicycling-energy-model. Tracks are private, except the European ones (doi:10.5281/zenodo.1202440). An AI system assisted with the analysis code and the drafting.
:::

# References

::: {custom-style="Reference"}
[1] Goodchild MF (1977) An evaluation of lattice solutions to the problem of corridor location. *Environ Plan A* 9:727–738.

[2] Huber DL, Church RL (1985) Transmission corridor location modeling. *J Transp Eng* 111:114–130.

[3] Antikainen H (2013) Comparison of different strategies for determining raster-based least-cost paths with a minimum amount of distortion. *Trans GIS* 17:96–108.

[4] Shirabe T (2008) Minimum work paths in elevated networks. *Networks* 52:88–97.

[5] Tobler W (1993) *Three presentations on geographical analysis and modeling*. NCGIA Technical Report 93-1.

[6] Johnson DB (1977) Efficient algorithms for shortest paths in sparse networks. *J ACM* 24:1–13.

[7] Hawker L et al. (2022) A 30 m global map of elevation with forests and buildings removed. *Environ Res Lett* 17:024016.

[8] Smith JE, Winkler RL (2006) The optimizer's curse: skepticism and postdecision surprise in decision analysis. *Manage Sci* 52:311–322.
:::
