from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from .world_bank import get_world_bank_long


SAMPLE_PATH = "data/sample_indicators.csv"


def _create_sample() -> pd.DataFrame:
    rng = np.random.default_rng(42)
    countries = [
        ("United States", "USA"),
        ("China", "CHN"),
        ("India", "IND"),
        ("Germany", "DEU"),
        ("Brazil", "BRA"),
        ("Nigeria", "NGA"),
        ("South Africa", "ZAF"),
        ("Indonesia", "IDN"),
        ("Mexico", "MEX"),
        ("France", "FRA"),
    ]
    years = list(range(1990, 2026))
    rows = []
    for country, iso3 in countries:
        base_gdp = rng.uniform(2_000, 50_000)
        gdp_growth = rng.uniform(0.01, 0.05)
        gini = rng.uniform(25, 55)
        life = rng.uniform(58, 82)
        school = rng.uniform(60, 98)
        beds = rng.uniform(0.5, 8.0)
        infant = rng.uniform(2, 60)
        co2 = rng.uniform(0.5, 18.0)
        for i, y in enumerate(years):
            shock = rng.normal(0, 0.03)
            rows.append(
                {
                    "country": country,
                    "iso3": iso3,
                    "year": y,
                    "gdp_per_capita": base_gdp * (1 + gdp_growth + shock) ** max(0, i),
                    "gini": min(max(gini + rng.normal(0, 0.8), 20), 70),
                    "school_enrollment": min(max(school + rng.normal(0, 0.6), 40), 100),
                    "life_expectancy": min(max(life + rng.normal(0, 0.2), 45), 85),
                    "hospital_beds": max(beds + rng.normal(0, 0.1), 0.1),
                    "infant_mortality": max(infant + rng.normal(0, 1.5), 1.0),
                    "co2_per_capita": max(co2 + rng.normal(0, 0.3), 0.1),
                }
            )
    return pd.DataFrame(rows)


def get_sample_data() -> pd.DataFrame:
    try:
        return pd.read_csv(SAMPLE_PATH)
    except Exception:
        df = _create_sample()
        try:
            df.to_csv(SAMPLE_PATH, index=False)
        except Exception:
            pass
        return df


def load_world_bank_data() -> pd.DataFrame:
    try:
        df = get_world_bank_long()
        # Ensure required columns exist; if not, fallback
        required = {"country", "iso3", "year"}
        if not required.issubset(df.columns):
            return get_sample_data()
        return df
    except Exception:
        return get_sample_data()


