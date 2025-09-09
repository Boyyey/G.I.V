from __future__ import annotations

from typing import Literal

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression


def _scenario_adjustment(scenario: str) -> float:
    if scenario == "Green growth":
        return 0.15
    if scenario == "Crisis decade":
        return -0.15
    return 0.0


def forecast_indicator(
    history: pd.DataFrame,
    *,
    indicator: str,
    scenario: str = "Business as usual",
    horizon_years: int = 25,
) -> pd.DataFrame:
    hist = history.dropna().copy()
    if not {"year", indicator}.issubset(hist.columns):
        raise ValueError("history must contain 'year' and indicator column")

    X = hist[["year"]].values.astype(float)
    y = hist[indicator].values.astype(float)

    if len(hist) < 3:
        # fallback: naive continuation
        last_year = int(hist["year"].max()) if len(hist) else 2024
        last_val = float(y[-1]) if len(y) else 0.0
        years = list(range(last_year + 1, last_year + 1 + horizon_years))
        vals = np.full(len(years), last_val)
        return pd.DataFrame({"year": years, indicator: vals})

    model = LinearRegression()
    model.fit(X, y)

    last_year = int(hist["year"].max())
    future_years = np.arange(last_year + 1, last_year + 1 + horizon_years)
    preds = model.predict(future_years.reshape(-1, 1))

    # Scenario adjustment: proportional to historical slope magnitude
    slope = float(model.coef_[0])
    adj = _scenario_adjustment(scenario) * slope
    preds = preds + adj * np.arange(1, len(preds) + 1)

    out = pd.DataFrame({"year": future_years, indicator: preds})
    if indicator.lower() in {"gini"}:
        out[indicator] = out[indicator].clip(10, 90)
    if indicator.lower() in {"life_expectancy"}:
        out[indicator] = out[indicator].clip(30, 95)
    if indicator.lower() in {"co2_per_capita"}:
        out[indicator] = out[indicator].clip(0, None)
    return out


