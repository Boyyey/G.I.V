from __future__ import annotations

import numpy as np
import pandas as pd


def _min_max_normalize(series: pd.Series) -> pd.Series:
    values = series.astype(float)
    vmin, vmax = np.nanmin(values), np.nanmax(values)
    if np.isclose(vmin, vmax):
        return pd.Series(np.zeros(len(values)), index=series.index)
    return (values - vmin) / (vmax - vmin)


def compute_inequality_index(
    *,
    wealth: pd.Series,
    education: pd.Series,
    healthcare: pd.Series,
    climate: pd.Series,
    weights: tuple[float, float, float, float] = (0.35, 0.25, 0.25, 0.15),
) -> pd.Series:
    w_wealth, w_edu, w_health, w_climate = weights

    # Higher Gini -> more inequality
    n_wealth = _min_max_normalize(wealth)
    # Higher education, life expectancy -> less inequality (invert)
    n_education = 1.0 - _min_max_normalize(education)
    n_healthcare = 1.0 - _min_max_normalize(healthcare)
    # Higher CO2 per capita -> more inequality pressure (proxy for climate burden)
    n_climate = _min_max_normalize(climate)

    index = (
        w_wealth * n_wealth
        + w_edu * n_education
        + w_health * n_healthcare
        + w_climate * n_climate
    )
    return index.clip(0, 1)


