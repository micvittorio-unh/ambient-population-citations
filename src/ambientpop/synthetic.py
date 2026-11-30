"""Synthetic region: towns with residents, jobs, a highway corridor, commuting flows
and traffic stops that record the driver's town of residence and the zone type."""
import numpy as np
import pandas as pd


def make_region(n_towns=25, seed=0, stops_per_1000_vehicle_hours=0.4):
    rng = np.random.default_rng(seed)
    xy = rng.uniform(0, 60, (n_towns, 2))
    names = [f"Town{k:02d}" for k in range(n_towns)]
    residents = pd.Series(rng.lognormal(9.6, 0.6, n_towns).round(), names)
    jobs = pd.Series((residents * rng.lognormal(-0.5, 0.8, n_towns)).round(), names)
    hubs = rng.choice(n_towns, 3, replace=False)
    jobs.iloc[hubs] *= 6                                       # employment / retail centres
    highway = pd.Series(np.abs(xy[:, 1] - 30) < 6, names)      # towns on an interstate corridor
    dist = pd.DataFrame(np.hypot(*(xy[:, None, :] - xy[None, :, :]).transpose(2, 0, 1)) + 2, names, names)
    # daily vehicle-hours spent in town j by residents of town i (gravity)
    T = np.outer(residents, jobs) / dist.to_numpy() ** 2
    np.fill_diagonal(T, 0)
    T = T / T.sum() * residents.sum() * 0.35                    # 35% of residents travel out daily
    local = residents.to_numpy() * 0.6                          # residents driving locally
    through = np.where(highway, rng.uniform(3000, 9000, n_towns), 0)
    rows = []
    for j in range(n_towns):
        exposure = {names[i]: T[i, j] for i in range(n_towns) if T[i, j] > 0}
        exposure[names[j]] = local[j]
        exposure["OUT_OF_STATE"] = through[j]
        lam = {k: v * stops_per_1000_vehicle_hours / 1000 * 365 for k, v in exposure.items()}
        for origin, l in lam.items():
            k = rng.poisson(l)
            if k == 0:
                continue
            res = origin == names[j]
            p_zone = [0.65, 0.25, 0.10] if res else ([0.10, 0.45, 0.45] if origin == "OUT_OF_STATE" else [0.2, 0.65, 0.15])
            zones = rng.choice(["residential", "commercial", "highway"], k, p=p_zone)
            rows.append(pd.DataFrame({"stop_town": names[j], "res_town": origin, "zone": zones}))
    cit = pd.concat(rows, ignore_index=True)
    true_ratio = pd.Series((T.sum(0) + through) / local, names)   # visitor : resident vehicle-hours
    return {"citations": cit, "residents": residents, "jobs": jobs, "highway": highway, "dist": dist,
            "through": pd.Series(through, names), "true_visitor_ratio": true_ratio}
