"""Residential vs. non-residential zones: who gets stopped where?"""
import pandas as pd
from scipy import stats


def zone_comparison(cit, zone_col="zone"):
    """Non-resident share of citations by zone type (e.g. 'residential', 'commercial',
    'highway'), with a chi-square test of independence. Zone type comes from joining
    stop coordinates to a zoning or land-use layer."""
    c = cit.assign(non_resident=cit["res_town"] != cit["stop_town"])
    tab = pd.crosstab(c[zone_col], c["non_resident"])
    chi2, p, _, _ = stats.chi2_contingency(tab)
    share = c.groupby(zone_col)["non_resident"].mean().rename("non_resident_share")
    return share.to_frame().join(tab.sum(1).rename("n")), {"chi2": chi2, "p_value": p}
