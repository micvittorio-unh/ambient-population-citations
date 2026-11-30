import numpy as np
import pandas as pd
from ambientpop import (ambient_population, compare_rates, decompose_citations, fit_gravity, make_region,
                        od_matrix, town_summary, zone_comparison)

R = make_region(20, seed=2)
S = ambient_population(town_summary(R["citations"], R["residents"]))


def test_summary_consistency():
    assert (S.resident + S.non_resident == S.citations).all()
    assert S.non_resident_share.between(0, 1).all()


def test_ambient_ratio_recovered():
    r = np.corrcoef(S.visitor_resident_ratio, R["true_visitor_ratio"].reindex(S.index))[0, 1]
    assert r > 0.95
    assert (S.ambient_population >= S.residents).all()


def test_gravity_signs():
    od = od_matrix(R["citations"][R["citations"].res_town != "OUT_OF_STATE"])
    g = fit_gravity(od, R["residents"], R["jobs"], R["dist"])
    assert g.params["log_pop_o"] > 0 and g.params["log_attr_d"] > 0 and g.params["log_dist"] < -1


def test_decomposition_and_zones():
    _, dec = decompose_citations(S, R["residents"], R["jobs"], R["through"])
    assert dec.attraction_share.between(0, 1).all()
    z, t = zone_comparison(R["citations"])
    assert z.loc["residential", "non_resident_share"] < z.loc["commercial", "non_resident_share"] and t["p_value"] < 1e-6


def test_compare_rates():
    c = pd.Series([10, 10], ["a", "b"]); d, rho = compare_rates(c, pd.Series([100, 1000], ["a", "b"]), pd.Series([1000, 1000], ["a", "b"]))
    assert d.loc["a", "rate_resident"] == 100 and d.loc["a", "rate_ambient"] == 10
