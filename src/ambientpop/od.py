"""From citation records to resident/non-resident indicators.

Each record needs: ``stop_town`` (where the stop happened) and ``res_town`` (driver's
town of residence; ``None``/NaN for unknown or out-of-state if you prefer to drop).
Traffic stops are a *sample of who is on the road* in a place — imperfect (enforcement
is not random), but available for every town, every day, at no cost.
"""
import numpy as np
import pandas as pd


def od_matrix(cit, origin="res_town", dest="stop_town"):
    """Residence (rows) × stop location (columns) count matrix."""
    return pd.crosstab(cit[origin], cit[dest])


def town_summary(cit, residents: pd.Series):
    """Per stop-town: citations, resident vs non-resident counts and shares, and
    citations per 1,000 residents."""
    c = cit.assign(is_res=cit["res_town"] == cit["stop_town"])
    g = c.groupby("stop_town")
    s = pd.DataFrame({"citations": g.size(), "resident": g["is_res"].sum()})
    s["non_resident"] = s["citations"] - s["resident"]
    s["non_resident_share"] = s["non_resident"] / s["citations"]
    s["residents"] = residents.reindex(s.index)
    s["per_1000_residents"] = 1000 * s["citations"] / s["residents"]
    return s


def ambient_population(summary, exposure_ratio=1.0):
    """Daily ambient (on-the-road) population estimate.

    If residents and visitors are equally exposed to being stopped, the
    non-resident:resident citation ratio estimates the visitor:resident ratio
    among people present, so ambient = residents × (1 + ratio / exposure_ratio).
    ``exposure_ratio`` > 1 means visitors drive more per person-hour present (e.g.
    through-traffic on highways) — set it from traffic counts if available.
    """
    ratio = summary["non_resident"] / summary["resident"].clip(lower=1)
    out = summary.copy()
    out["visitor_resident_ratio"] = ratio / exposure_ratio
    out["ambient_population"] = out["residents"] * (1 + out["visitor_resident_ratio"])
    out["transit_share_of_ambient"] = 1 - out["residents"] / out["ambient_population"]
    return out
