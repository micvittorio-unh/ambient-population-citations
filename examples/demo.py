"""Demo: estimate resident vs. transit (ambient) population from traffic-citation records,
model flows, compare residential vs. non-residential zones, and show how the
denominator changes town rankings.

    python examples/demo.py [--quick]
"""
import argparse
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ambientpop import (ambient_population, compare_rates, decompose_citations, fit_gravity, make_region,
                        od_matrix, town_summary, zone_comparison)

ap = argparse.ArgumentParser(); ap.add_argument("--quick", action="store_true")
args = ap.parse_args()
out = pathlib.Path("outputs"); out.mkdir(exist_ok=True)

R = make_region(15 if args.quick else 25, seed=5)
cit = R["citations"]
print(f"{len(cit):,} citations in {cit.stop_town.nunique()} towns")
S = ambient_population(town_summary(cit, R["residents"]))
r = np.corrcoef(S["visitor_resident_ratio"], R["true_visitor_ratio"].reindex(S.index))[0, 1]
print(f"Estimated vs true visitor:resident ratio, r = {r:.3f}")
print(S.sort_values("transit_share_of_ambient", ascending=False)
      [["residents", "non_resident_share", "ambient_population", "transit_share_of_ambient"]].head(6).round(2).to_string())

od = od_matrix(cit[cit.res_town != "OUT_OF_STATE"])
g = fit_gravity(od, R["residents"], R["jobs"], R["dist"])
print("\nGravity model (non-resident flows):", g.params.round(2).to_dict())
res, dec = decompose_citations(S, R["residents"], R["jobs"], R["through"])
print("Share of expected citations driven by jobs/through-traffic (top 5 towns):")
print(dec.sort_values("attraction_share", ascending=False).attraction_share.head().round(2).to_string())

zones, test = zone_comparison(cit)
print("\nNon-resident share by zone:\n", zones.round(2).to_string(), f"\nchi² p = {test['p_value']:.1e}")

# A crime that happens in proportion to people present (e.g. larceny) — rates per resident mislead
rng = np.random.default_rng(1)
larceny = rng.poisson(S["ambient_population"] * 0.01)
rates, rho = compare_rates(larceny, S["residents"], S["ambient_population"])
print(f"\nLarceny-rate rankings, per-resident vs per-ambient: Spearman ρ = {rho['spearman_rho']:.2f}")

fig, ax = plt.subplots(1, 3, figsize=(17, 5))
ax[0].scatter(R["true_visitor_ratio"].reindex(S.index), S["visitor_resident_ratio"], c=R["highway"].reindex(S.index), cmap="coolwarm")
lim = [0, S["visitor_resident_ratio"].max() * 1.05]; ax[0].plot(lim, lim, "k:")
ax[0].set_xlabel("true visitor:resident ratio"); ax[0].set_ylabel("estimated from citations")
ax[0].set_title(f"Ambient-population recovery (r = {r:.2f}; red = highway towns)")
zones["non_resident_share"].plot.bar(ax=ax[1], color=["tab:gray", "tab:orange", "tab:red"])
ax[1].set_title("Non-resident share of citations by zone"); ax[1].set_ylim(0, 1)
ax[2].scatter(rates.rank_resident, rates.rank_ambient)
for t, rw in rates.iterrows():
    if abs(rw.rank_change) >= 5: ax[2].annotate(t, (rw.rank_resident, rw.rank_ambient), fontsize=7)
ax[2].plot([1, len(rates)], [1, len(rates)], "k:"); ax[2].set_xlabel("rank, rate per resident")
ax[2].set_ylabel("rank, rate per ambient population"); ax[2].set_title("The denominator changes the 'worst' towns")
fig.tight_layout(); fig.savefig(out / "ambient_population.png", dpi=120)
print("saved", out / "ambient_population.png")
