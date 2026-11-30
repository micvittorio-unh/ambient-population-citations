"""The denominator problem: rates per resident vs. per ambient population."""
import pandas as pd
from scipy import stats


def compare_rates(counts: pd.Series, residents: pd.Series, ambient: pd.Series, per=1000):
    """Rates under both denominators, rank change, and Spearman correlation of rankings.
    Towns with many visitors (malls, highways, job centres) look 'high-risk' per resident
    but often ordinary per person actually present (Andresen, 2011)."""
    d = pd.DataFrame({"count": counts, "rate_resident": per * counts / residents,
                      "rate_ambient": per * counts / ambient})
    d["rank_resident"] = d["rate_resident"].rank(ascending=False)
    d["rank_ambient"] = d["rate_ambient"].rank(ascending=False)
    d["rank_change"] = d["rank_resident"] - d["rank_ambient"]
    rho, p = stats.spearmanr(d["rate_resident"], d["rate_ambient"])
    return d.sort_values("rank_resident"), {"spearman_rho": rho, "p_value": p}
