from __future__ import annotations

import base64
from io import BytesIO
from typing import Tuple

import pandas as pd
import plotly.express as px


def _plot_to_base64(fig) -> str:
    # Streamlit supports HTML directly, but we keep base64 option if needed
    buf = BytesIO()
    fig.write_image(buf, format="png") if hasattr(fig, "write_image") else None
    if buf.getbuffer().nbytes == 0:
        return ""
    data = base64.b64encode(buf.getvalue()).decode()
    return f"data:image/png;base64,{data}"


def generate_html_report(df: pd.DataFrame) -> str:
    top = df.groupby("country")["inequality_index"].mean().sort_values(ascending=False).head(10)
    fig = px.bar(top[::-1])
    img64 = _plot_to_base64(fig)

    style = """
    <style>
    body { font-family: -apple-system, Segoe UI, Roboto, Arial; margin: 24px; }
    h1 { margin-bottom: 8px; }
    .section { margin: 24px 0; }
    .note { color: #666; font-size: 0.9em; }
    </style>
    """

    html = f"""
    <html><head><meta charset='utf-8'>{style}</head>
    <body>
      <h1>Global Inequality Visualizer — Report</h1>
      <div class='note'>Data: sample subset. Replace with official sources for production.</div>

      <div class='section'>
        <h2>Top inequality index (avg)</h2>
        {'<img src="' + img64 + '" style="max-width:100%" />' if img64 else '<div>[Chart preview available in app]</div>'}
        <pre>{top.to_string()}</pre>
      </div>

      <div class='section'>
        <h2>Method (brief)</h2>
        <p>
        Composite index from normalized components: wealth (Gini, higher worse),
        education (school enrollment, higher better), healthcare (life expectancy, higher better),
        climate (CO₂ per capita, higher worse). Weights: 0.35/0.25/0.25/0.15.
        </p>
      </div>
    </body></html>
    """
    return html


