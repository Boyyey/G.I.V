from __future__ import annotations

from typing import Dict, Iterable, List

import numpy as np
import pandas as pd

from .inequality_index import compute_inequality_index


def run_policy_simulation(
    base_df: pd.DataFrame,
    countries: Iterable[str],
    policies: Dict[str, float],
    shocks: Iterable[str],
    n_paths: int = 200,
) -> pd.DataFrame:
    df = base_df.copy()
    df = df[df["country"].isin(list(countries))]

    # Compute baseline inequality
    df["inequality_index"] = compute_inequality_index(
        wealth=df["gini"],
        education=df["school_enrollment"],
        healthcare=df["life_expectancy"],
        climate=df["co2_per_capita"],
    )

    # Simple effect sizes (tunable)
    health_effect = 0.10 * policies.get("healthcare", 0.0)
    edu_effect = 0.10 * policies.get("education", 0.0)
    tax_effect = 0.12 * policies.get("taxes", 0.0)
    ren_effect = 0.05 * policies.get("renewables", 0.0)

    # Shock magnitudes
    shock_map = {
        "pandemic": 0.08,
        "war": 0.12,
        "recession": 0.06,
    }
    shock_total = sum(shock_map[s] for s in shocks if s in shock_map)

    years = list(range(int(df["year"].max()) + 1, 2051))
    outputs: List[pd.DataFrame] = []
    rng = np.random.default_rng(0)

    for _ in range(n_paths):
        sim_rows = []
        for (country, iso3), g in df.groupby(["country", "iso3"]):
            last_row = g.sort_values("year").iloc[-1]
            current_idx = float(last_row["inequality_index"])
            for y in years:
                drift = -0.03 * (health_effect + edu_effect + tax_effect + ren_effect)
                noise = rng.normal(0, 0.02)
                shock = rng.normal(shock_total, 0.02) if rng.random() < 0.25 else 0.0
                next_idx = np.clip(current_idx + drift + noise + shock, 0.0, 1.0)
                sim_rows.append({"country": country, "iso3": iso3, "year": y, "inequality_index": next_idx})
                current_idx = next_idx
        outputs.append(pd.DataFrame(sim_rows))

    # Average across paths
    sim_df = pd.concat(outputs, ignore_index=True)
    sim_df = sim_df.groupby(["country", "iso3", "year"], as_index=False)["inequality_index"].mean()
    return sim_df


