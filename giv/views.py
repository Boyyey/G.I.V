from __future__ import annotations

from typing import Dict, Optional

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from .data import get_sample_data, load_world_bank_data
from .geo import load_world_geojson, feature_iso3
from .inequality_index import compute_inequality_index
from .simulator import run_policy_simulation
from .forecast import forecast_indicator
from .report import generate_html_report


@st.cache_data(show_spinner=False)
def _world_geojson() -> dict:
    return load_world_geojson()


def render_overview() -> None:
    df = get_sample_data()
    df["inequality_index"] = compute_inequality_index(
        wealth=df["gini"],
        education=df["school_enrollment"],
        healthcare=df["life_expectancy"],
        climate=df["co2_per_capita"],
    )

    # Hero
    st.markdown(
        """
        <div class="giv-card" style="padding:24px; background: linear-gradient(135deg, rgba(91,158,227,0.12), rgba(34,197,94,0.10)); border: 1px solid var(--border)">
          <div style="display:flex; align-items:center; gap:18px; flex-wrap:wrap;">
            <img src="assets/logo.svg" width="42"/>
            <div>
              <div style="font-size:22px; font-weight:800; letter-spacing:0.3px;">Track. Simulate. Forecast.</div>
              <div class="giv-note">A modern lens on inequality across wealth, education, healthcare, and climate.</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # KPIs
    n_countries = int(df["country"].nunique())
    years_span = f"{int(df['year'].min())}–{int(df['year'].max())}"
    avg_idx = float(df["inequality_index"].mean())
    life = float(df["life_expectancy"].mean())

    st.markdown("<div class='giv-kpis'>", unsafe_allow_html=True)
    st.markdown(f"<div class='giv-kpi'><div class='label'>Countries</div><div class='value'>{n_countries}</div></div>", unsafe_allow_html=True)
    st.markdown(f"<div class='giv-kpi'><div class='label'>Years Covered</div><div class='value'>{years_span}</div></div>", unsafe_allow_html=True)
    st.markdown(f"<div class='giv-kpi'><div class='label'>Inequality Index (avg)</div><div class='value'>{avg_idx:.2f}</div></div>", unsafe_allow_html=True)
    st.markdown(f"<div class='giv-kpi'><div class='label'>Life Expectancy (avg)</div><div class='value'>{life:.1f}</div></div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # Tabs with explanations
    t1, t2, t3 = st.tabs(["Overview", "Data Sources", "Methodology"])
    with t1:
        st.write("Use the World Map to explore indicators by year, run the Policy Simulator to test strategies, and generate a shareable Report.")
        st.dataframe(df.head(20), use_container_width=True)
    with t2:
        st.markdown("- World Bank Open Data — GDP, Gini, Education, CO₂, Health")
        st.markdown("- UNDP, WHO — supplemental indicators (planned)")
    with t3:
        st.markdown("""
        The Inequality Index is a composite metric combining:
        - Wealth (Gini, higher is worse)
        - Education (school enrollment, higher is better)
        - Healthcare (life expectancy, higher is better)
        - Climate (CO₂ per capita, higher is worse)
        Weights: 0.35, 0.25, 0.25, 0.15.
        """)


def render_map() -> None:
    st.caption("Interactive world map — select indicator and year")

    data_source = st.radio("Data source", ["Sample", "World Bank (download)"])
    if data_source == "World Bank (download)":
        with st.spinner("Loading World Bank indicators..."):
            df = load_world_bank_data()
    else:
        df = get_sample_data()

    indicator = st.selectbox(
        "Indicator",
        [
            "gdp_per_capita",
            "gini",
            "school_enrollment",
            "life_expectancy",
            "hospital_beds",
            "infant_mortality",
            "co2_per_capita",
        ],
        index=1,
    )

    year = int(st.slider("Year", min_value=int(df.year.min()), max_value=int(df.year.max()), value=int(df.year.max())))
    dfy = df[df["year"] == year].copy()
    if dfy[indicator].notna().sum() == 0:
        st.warning("No data for the selected indicator/year. Try a different year or source.")

    geojson = _world_geojson()
    # Detect feature id property among common candidates
    fid_candidates = ["ISO_A3", "ADM0_A3", "iso_a3", "WB_A3", "ADM0_A3_US"]
    fid_key = None
    try:
        first_props = (geojson.get("features", [])[0] or {}).get("properties", {})
        for cand in fid_candidates:
            if cand in first_props:
                fid_key = cand
                break
    except Exception:
        fid_key = None

    # Normalize iso3 codes
    dfy["iso3_upper"] = dfy["iso3"].astype(str).str.upper()

    if geojson.get("features") and fid_key:
        fig = px.choropleth(
            dfy,
            locations="iso3_upper",
            color=indicator,
            hover_name="country",
            color_continuous_scale="YlOrRd",
            projection="natural earth",
            geojson=geojson,
            featureidkey=f"properties.{fid_key}",
        )
    else:
        fig = px.choropleth(
            dfy,
            locations="iso3_upper",
            color=indicator,
            hover_name="country",
            color_continuous_scale="YlOrRd",
            projection="natural earth",
        )
        fig.update_geos(scope="world")
    st.plotly_chart(fig, use_container_width=True)


def render_policy_simulator() -> None:
    df = get_sample_data()
    countries = sorted(df["country"].unique())

    st.caption("Apply policies and simulate outcomes to 2050 with basic dynamics.")
    selected_countries = st.multiselect("Countries", countries, default=countries[:5])
    healthcare = st.slider("Healthcare investment", 0.0, 1.0, 0.2, 0.05)
    education = st.slider("Education subsidy", 0.0, 1.0, 0.2, 0.05)
    taxes = st.slider("Wealth redistribution (tax)", 0.0, 1.0, 0.1, 0.05)
    renewables = st.slider("Renewable energy push", 0.0, 1.0, 0.3, 0.05)

    shocks = st.multiselect(
        "Random shocks",
        ["pandemic", "war", "recession"],
        default=["recession"],
    )
    n_paths = st.number_input("Monte Carlo paths", 50, 2000, 200, 50)

    if st.button("Run simulation"):
        with st.spinner("Simulating ..."):
            sim_df = run_policy_simulation(
                df,
                selected_countries,
                policies={
                    "healthcare": healthcare,
                    "education": education,
                    "taxes": taxes,
                    "renewables": renewables,
                },
                shocks=shocks,
                n_paths=int(n_paths),
            )
        st.success("Done.")
        st.line_chart(sim_df.set_index("year").groupby("year")["inequality_index"].mean(), use_container_width=True)


def render_predictions() -> None:
    df = get_sample_data()
    indicator = st.selectbox(
        "Forecast indicator",
        ["gdp_per_capita", "gini", "life_expectancy", "co2_per_capita"],
    )
    scenario = st.selectbox("Scenario", ["Business as usual", "Green growth", "Crisis decade"]) 
    country = st.selectbox("Country", sorted(df["country"].unique()))

    hist = df[df["country"] == country][["year", indicator]].dropna()
    with st.spinner("Forecasting..."):
        fcst = forecast_indicator(hist, indicator=indicator, scenario=scenario, horizon_years=25)
    st.line_chart(fcst.set_index("year")[indicator], use_container_width=True)


def render_uploads() -> None:
    st.caption("Upload CSV or Excel with columns: country, iso3, year, <your_columns>")
    uploaded = st.file_uploader("Upload file", type=["csv", "xlsx"])
    if uploaded is None:
        st.info("No file uploaded. Showing sample dataset.")
        st.dataframe(get_sample_data().head(50), use_container_width=True)
        return

    try:
        if uploaded.name.endswith(".csv"):
            df = pd.read_csv(uploaded)
        else:
            df = pd.read_excel(uploaded)
        st.success(f"Loaded {len(df):,} rows")
        st.dataframe(df.head(50), use_container_width=True)
    except Exception as exc:
        st.error(f"Failed to parse file: {exc}")


def render_correlation_explorer() -> None:
    df = get_sample_data()
    numeric_cols = [c for c in df.columns if df[c].dtype != "O" and c not in ["year"]]
    x = st.selectbox("X variable", numeric_cols, index=max(0, numeric_cols.index("school_enrollment") if "school_enrollment" in numeric_cols else 0))
    y = st.selectbox("Y variable", numeric_cols, index=max(0, numeric_cols.index("life_expectancy") if "life_expectancy" in numeric_cols else 0))
    year = int(st.slider("Year", int(df.year.min()), int(df.year.max()), int(df.year.max())))
    dfx = df[df["year"] == year]
    fig = px.scatter(dfx, x=x, y=y, hover_name="country", trendline="ols")
    st.plotly_chart(fig, use_container_width=True)


def render_report() -> None:
    df = get_sample_data()
    df["inequality_index"] = compute_inequality_index(
        wealth=df["gini"],
        education=df["school_enrollment"],
        healthcare=df["life_expectancy"],
        climate=df["co2_per_capita"],
    )
    html = generate_html_report(df)
    st.download_button("Download report (HTML)", data=html, file_name="giv_report.html", mime="text/html")
    st.components.v1.html(html, height=600, scrolling=True)


