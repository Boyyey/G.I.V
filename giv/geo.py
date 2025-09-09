from __future__ import annotations

import json
import os
from typing import Dict, Optional

import requests


NE50_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson"
CACHE_PATH = os.path.join("data", "cache", "ne_50m_countries.geojson")
os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)


def _write_cache(path: str, data: str) -> None:
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(data)
    except Exception:
        pass


def _read_cache(path: str) -> Optional[str]:
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return None


def load_world_geojson() -> Dict:
    cached = _read_cache(CACHE_PATH)
    if cached:
        try:
            return json.loads(cached)
        except Exception:
            pass

    try:
        resp = requests.get(NE50_URL, timeout=30)
        resp.raise_for_status()
        text = resp.text
        _write_cache(CACHE_PATH, text)
        return json.loads(text)
    except Exception:
        return {"type": "FeatureCollection", "features": []}


def feature_iso3(feature: Dict) -> Optional[str]:
    props = feature.get("properties") or {}
    for key in [
        "iso_a3", "adm0_a3", "WB_A3", "ISO_A3", "ADM0_A3",
        "wb_a3", "iso3", "ISO3",
    ]:
        val = props.get(key)
        if isinstance(val, str) and len(val) == 3:
            return val.upper()
    return None


