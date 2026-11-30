# ambient-population-citations

**Use traffic-citation records, specifically the driver's town of residence versus the town of the stop, to separate the daily resident population from the transit/visitor population. Then use the right denominator for crime and enforcement rates.**

![CI](https://github.com/micvittorio-unh/ambient-population-citations/actions/workflows/ci.yml/badge.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)

![demo](docs/figures/ambient_population.png)

## The problem

Crime and enforcement rates are almost always computed **per resident**. Towns with malls, job centres, hospitals or an interstate host far more people during the day than live there. Their per-resident rates look alarming, and that distorts resource allocation, rankings and research (the **denominator problem**; Andresen, 2006, 2011).

Ambient-population products such as LandScan, mobile-phone data and Census commuting flows are coarse, costly or out of date. Traffic stops, however, record **who is on the road, where and when**, every day. Many jurisdictions publish stop data with a driver-residence field. In Connecticut, for example, the statewide racial-profiling stop data includes whether the driver resides in the town of the stop.

## What the toolkit does

| Function | Output |
|---|---|
| `town_summary` | Citations, resident vs. non-resident counts and shares, per-1,000-resident rates |
| `ambient_population` | Visitor:resident ratio → **daily ambient population** and **transit share**, with an exposure-ratio adjustment |
| `od_matrix`, `fit_gravity` | Residence × stop-location flows; **Poisson gravity model** (origin population, destination attraction, distance decay) |
| `decompose_citations` | Negative-binomial model separating citations driven by **residents** from those driven by **non-residential attraction** (jobs, retail, through-traffic) |
| `zone_comparison` | Non-resident share in **residential vs. commercial vs. highway** zones, with a χ² test |
| `compare_rates` | Per-resident vs. per-ambient rates and the **rank changes** between them |

## Demo results (synthetic region, 25 towns)

```
Estimated vs true visitor:resident ratio, r = 0.999
Gravity model: log_pop_o 1.01, log_attr_d 1.00, log_dist −1.99   (true: 1, 1, −2)
Non-resident share — residential 0.16 | highway 0.53 | commercial 0.62
Larceny-rate rankings, per-resident vs per-ambient: Spearman ρ = 0.05
```

The last line is the key result. For a crime that occurs where people *are*, ranking towns per resident is almost unrelated to the true ranking.

## Quick start

```bash
pip install -e ".[dev]"
python examples/demo.py
```

```python
import pandas as pd
from ambientpop import town_summary, ambient_population
cit = pd.read_csv("stops.csv")          # needs stop_town, res_town (+ zone if available)
S = ambient_population(town_summary(cit, residents_by_town))
```

## Assumptions and caveats

- Stops are **not a random sample**. Enforcement intensity varies by place, time and possibly driver characteristics. Compare within the same agency and period, and test sensitivity with `exposure_ratio`.
- Residence fields can be missing or coded differently. Report coverage.
- Ambient population here means people **on the road**. Combine it with LODES/ACS commuting data or mobile-device counts for pedestrians and visitors who do not drive.
- Stop data is sensitive. Publish only aggregated results.

## Data sources

State traffic-stop datasets (e.g. Connecticut CTRP3, Stanford Open Policing Project) · US Census LODES (jobs by block) · ACS commuting flows · state DOT traffic counts (AADT) · municipal zoning layers

## References

- Andresen, M. A. (2006). Crime measures and the spatial analysis of criminal activity. *British Journal of Criminology*, 46(2), 258–285. https://doi.org/10.1093/bjc/azi054 — *Why here:* Shows that crime rates computed with an ambient population differ from residential rates; the comparison done in `rates.py`.
- Andresen, M. A. (2011). The ambient population and crime analysis. *The Professional Geographer*, 63(2), 193–212. — *Why here:* Reviews ambient-population measures for crime analysis; frames traffic stops as a new, open proxy.
- Boivin, R., & Felson, M. (2018). Crimes by visitors versus crimes by residents: The influence of visitor inflows. *Journal of Quantitative Criminology*, 34(2), 465–480. https://doi.org/10.1007/s10940-017-9341-1 — *Why here:* Separates crimes by visitors and residents; the conceptual model behind the resident/non-resident decomposition in `models.py`.
- Pierson, E., et al. (2020). A large-scale analysis of racial disparities in police stops across the United States. *Nature Human Behaviour*, 4(7), 736–745. https://doi.org/10.1038/s41562-020-0858-1 — *Why here:* Built the national standardised stop dataset (Stanford Open Policing Project) and shows stops reflect police decisions as well as traffic. Read it as a caveat: stop counts measure the population on the road only after accounting for enforcement intensity.

## Citation and license

See [`CITATION.cff`](CITATION.cff). MIT-licensed.

---
Developed by **Michele Vittorio**, Center for Analytics, University of New Haven.
