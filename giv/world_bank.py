from __future__ import annotations

import json
import os
import time
from typing import Dict, Iterable, List, Optional, Tuple

import pandas as pd
import requests


CACHE_DIR = os.path.join("data", "cache")
os.makedirs(CACHE_DIR, exist_ok=True)


INDICATORS: Dict[str, str] = {
    # GDP per capita (constant 2015 US$)
    "gdp_per_capita": "NY.GDP.PCAP.KD",
    # Gini index
    "gini": "SI.POV.GINI",
    # School enrollment, primary (% gross)
    "school_enrollment": "SE.PRM.ENRR",
    # Life expectancy at birth, total (years)
    "life_expectancy": "SP.DYN.LE00.IN",
    # Hospital beds (per 1,000 people)
    "hospital_beds": "SH.MED.BEDS.ZS",
    # Mortality rate, infant (per 1,000 live births)
    "infant_mortality": "SP.DYN.IMRT.IN",
    # CO2 emissions (metric tons per capita)
    "co2_per_capita": "EN.ATM.CO2E.PC",
}


def _cache_path(name: str) -> str:
    return os.path.join(CACHE_DIR, name)


def _read_cache(path: str, max_age_seconds: int) -> Optional[pd.DataFrame]:
    if not os.path.exists(path):
        return None
    if (time.time() - os.path.getmtime(path)) > max_age_seconds:
        return None
    try:
        return pd.read_csv(path)
    except Exception:
        return None


def _write_cache(path: str, df: pd.DataFrame) -> None:
    try:
        df.to_csv(path, index=False)
    except Exception:
        pass


def fetch_country_metadata() -> pd.DataFrame:
    cache = _read_cache(_cache_path("wb_countries.csv"), max_age_seconds=30 * 24 * 3600)
    if cache is not None:
        return cache

    url = "https://api.worldbank.org/v2/country?format=json&per_page=400"
    resp = requests.get(url, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    rows = []
    for entry in data[1]:
        rows.append(
            {
                "iso3": entry.get("id"),
                "name": entry.get("name"),
                "iso2": entry.get("iso2Code"),
                "region": (entry.get("region") or {}).get("value"),
                "incomeLevel": (entry.get("incomeLevel") or {}).get("value"),
            }
        )
    df = pd.DataFrame(rows)
    _write_cache(_cache_path("wb_countries.csv"), df)
    return df


def _fetch_indicator_series(indicator_code: str) -> pd.DataFrame:
    # World Bank API returns paged JSON. We'll pull up to 20,000 observations.
    url = f"https://api.worldbank.org/v2/country/all/indicator/{indicator_code}?format=json&per_page=20000"
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    if not isinstance(data, list) or len(data) < 2:
        return pd.DataFrame(columns=["iso3", "year", "value"])
    rows = []
    for rec in data[1]:
        country = (rec.get("country") or {}).get("id")
        date_str = rec.get("date")
        try:
            year = int(date_str)
        except Exception:
            continue
        val = rec.get("value")
        try:
            val = float(val) if val is not None else None
        except Exception:
            val = None
        rows.append({"iso3": country, "year": year, "value": val})
    return pd.DataFrame(rows)


def fetch_indicators(indicators: Iterable[str], max_age_seconds: int = 12 * 3600) -> pd.DataFrame:
    # Try cache
    cache = _read_cache(_cache_path("wb_all_indicators.csv"), max_age_seconds)
    if cache is not None:
        return cache

    series_frames: List[pd.DataFrame] = []
    for col_name in indicators:
        code = INDICATORS.get(col_name)
        if not code:
            continue
        df = _fetch_indicator_series(code)
        if df.empty:
            continue
        df = df.rename(columns={"value": col_name})
        series_frames.append(df)

    if not series_frames:
        return pd.DataFrame(columns=["iso3", "year", *list(indicators)])

    # Merge on iso3, year
    out = series_frames[0]
    for f in series_frames[1:]:
        out = pd.merge(out, f, on=["iso3", "year"], how="outer")

    # Attach country names
    countries = fetch_country_metadata()
    out = pd.merge(out, countries[["iso3", "name"]], on="iso3", how="left")
    out = out.rename(columns={"name": "country"})

    # Sort and filter sensible years
    out = out[(out["year"] >= 1960) & (out["year"] <= 2025)]
    out = out.sort_values(["country", "year"])  # country may be NaN for aggregates

    _write_cache(_cache_path("wb_all_indicators.csv"), out)
    return out


def get_world_bank_long() -> pd.DataFrame:
    cols = list(INDICATORS.keys())
    return fetch_indicators(cols)


