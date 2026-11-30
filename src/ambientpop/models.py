"""Statistical models for flows and town-level citation counts."""
import numpy as np
import pandas as pd
import statsmodels.api as sm


def fit_gravity(od: pd.DataFrame, origin_pop: pd.Series, dest_attr: pd.Series, dist: pd.DataFrame,
                include_internal=False):
    """Poisson gravity model of non-resident flows:
    log E[F_ij] = a + b·log(Pop_i) + c·log(Attr_j) − d·log(Dist_ij).
    ``dest_attr``: e.g. jobs or retail floor area. Returns statsmodels result."""
    rows = []
    for i in od.index:
        for j in od.columns:
            if i == j and not include_internal:
                continue
            rows.append((od.loc[i, j], np.log(origin_pop[i]), np.log(dest_attr[j]), np.log(dist.loc[i, j])))
    d = pd.DataFrame(rows, columns=["flow", "log_pop_o", "log_attr_d", "log_dist"])
    X = sm.add_constant(d[["log_pop_o", "log_attr_d", "log_dist"]])
    return sm.GLM(d["flow"], X, family=sm.families.Poisson()).fit(cov_type="HC0")


def decompose_citations(summary, residents, jobs, through_traffic=None):
    """Negative-binomial model of total citations per town:
    log E[C] = a + b·log(residents) + c·log(jobs) (+ d·log(through traffic)).
    Returns (result, DataFrame with the share of expected citations attributable to
    non-residential attraction, computed by setting jobs to their minimum)."""
    d = pd.DataFrame({"C": summary["citations"], "lr": np.log(residents.reindex(summary.index)),
                      "lj": np.log(jobs.reindex(summary.index))})
    cols = ["lr", "lj"]
    if through_traffic is not None:
        d["lt"] = np.log1p(through_traffic.reindex(summary.index)); cols.append("lt")
    X = sm.add_constant(d[cols])
    res = sm.GLM(d["C"], X, family=sm.families.NegativeBinomial(alpha=0.1)).fit()
    base = X.copy(); base["lj"] = d["lj"].min()
    if "lt" in base:
        base["lt"] = 0.0
    full, resid_only = res.predict(X), res.predict(base)
    out = pd.DataFrame({"expected": full, "expected_resident_driven": resid_only})
    out["attraction_share"] = 1 - out["expected_resident_driven"] / out["expected"]
    return res, out
