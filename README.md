# 🌍 GIV — Global Inequality Visualizer

> Track, visualize, simulate, and forecast global inequality across wealth, education, healthcare, and climate. Designed for students, NGOs, researchers, journalists, and policy makers. Built with Streamlit, Pandas, Plotly.

---

## ✨ Highlights
- 🚀 Interactive world map with time slider (1960 → 2025) and live World Bank data
- 🎮 Policy Simulator: apply healthcare, education, tax, renewables — see outcomes to 2050
- 🤖 Forecasts with scenario overlays: Business-as-usual, Green growth, Crisis decade
- 📊 Custom Inequality Index combining wealth, education, health, climate
- 📤 Upload your own CSV/XLSX and instantly visualize
- 🧪 Correlation Explorer: reveal relationships between variables
- 🧾 One-click HTML report generation with charts and insights
- 🎨 Modern, app-like UI (dark theme) with cards, KPIs, and tabs

---

## 🧱 Tech Stack
- Frontend: Streamlit + Plotly
- Data: Pandas, World Bank Open Data API
- Forecasting: scikit-learn (LinearRegression baseline)
- Maps: Natural Earth 1:50m GeoJSON (cached)
- Language: Python 3.9+

---

## 🖥️ Quickstart
```bash
pip install streamlit pandas plotly scikit-learn requests numpy
streamlit run app.py
```
- Open the app in your browser (typically `http://localhost:8501`).
- In World Map, switch to “World Bank (download)” to pull live indicators.

---

## 🗺️ Features in Depth

### 1) Interactive Inequality Map
- Choose indicators:
  - GDP per capita
  - Gini (inequality)
  - School enrollment
  - Life expectancy
  - Hospital beds
  - Infant mortality
  - CO₂ per capita
- Year slider with smooth transitions
- Natural Earth 1:50m GeoJSON with robust ISO3 matching
- Built-in fallback when GeoJSON isn’t available

### 2) Policy Simulator (Game Mode)
- Adjust policy sliders per scenario:
  - Healthcare investment
  - Education subsidy
  - Wealth redistribution (tax)
  - Renewables push
- Monte Carlo shocks (pandemic, war, recession)
- Aggregated inequality index to 2050
- Lightweight, reproducible dynamics

### 3) AI-Style Predictions
- Baseline Linear Regression over historical time series
- Scenario adjustments modify trajectory:
  - Business-as-usual
  - Green growth (positive shift)
  - Crisis decade (negative shift)
- Horizon: 25 years

### 4) Inequality Index (Custom Metric)
- Composite score built from normalized components:
  - Wealth (Gini) — higher is worse
  - Education (School enrollment) — higher is better
  - Healthcare (Life expectancy) — higher is better
  - Climate (CO₂ per capita) — higher is worse
- Weights: 0.35, 0.25, 0.25, 0.15

### 5) Personalized Insights (Planned)
- Choose your country to get a summary of inequality gaps
- Targeted policy recommendations
- Shareable report

### 6) Community Data Uploads
- Upload CSV/XLSX with columns: `country, iso3, year, <metrics>`
- Preview table
- Integrates into visualizations (planned joins)

### 7) Presentation Mode
- Auto-generate HTML report (downloadable) with charts and explanations
- Minimal branding, clear sections

---

## 🎨 Design & UX
- Dark, modern, app-like layout: cards, rounded corners, accent pills
- Structured Overview with hero, KPIs, and tabs for context
- Minimal top-level chrome, focus on the data and interactions
- Accessible color palette, large tap areas, responsive layout

---

## 📦 Project Structure
```
G.I.V/
├─ app.py                 # Streamlit entry
├─ giv/
│  ├─ data.py             # sample + world bank loaders
│  ├─ views.py            # all page renderers
│  ├─ pages.py            # page registry
│  ├─ forecast.py         # linear forecasting + scenarios
│  ├─ inequality_index.py # composite index
│  ├─ simulator.py        # policy simulator (Monte Carlo)
│  ├─ report.py           # HTML report generator
│  ├─ geo.py              # geojson loader & ISO3 helpers
│  ├─ world_bank.py       # World Bank API + caching
│  └─ __init__.py
├─ assets/
│  ├─ styles.css          # global custom stylesheet
│  └─ logo.svg            # minimal logo + gradient accent
├─ .streamlit/
│  └─ config.toml         # theme
└─ LICENSE                # MIT by AmirHosseinRasti
```

---

## 🔧 Configuration
- Theme colors in `.streamlit/config.toml`
- Global styles in `assets/styles.css`
- Natural Earth cache in `data/cache/`

---

## 📚 Data Notes
- Primary source: World Bank Open Data API
- The app caches indicator pulls for faster loads
- Some indicators may have missing values by country/year — use the year slider
- For serious analysis, replace sample data with your curated datasets

---

## 🧠 Methodology Details
- Normalization: min-max scaling on each component
- Directionality handled via inversion where higher is better
- Weighted sum to get composite index
- Policy simulator uses drift + noise + shock model for interpretability
- Forecasts use linear extrapolation with scenario adjustment proportional to slope

---

## 📈 Example: Adding a New Indicator
1. Add indicator mapping in `giv/world_bank.py` under `INDICATORS`
2. Fetch/merge with `fetch_indicators`
3. Expose in `views.render_map()` indicator selector
4. Update index logic if needed in `inequality_index.py`

---

## 🔌 Import/Export
- Upload: CSV/XLSX parsing via Pandas
- Export: HTML report via `giv/report.py`

---

## 🧪 Testing Ideas (Manual)
- Verify map coloring for several indicators and years
- Run simulation with/without shocks, verify trend direction
- Forecast a known series (e.g., life expectancy) and sanity check

---

## 🛡️ License
MIT © 2025 AmirHosseinRasti — see `LICENSE`.

---

## 🤝 Contributing
- Fork, create a feature branch, PR
- Please include screenshots/gifs for UI changes
- Use clear commit messages and keep changes scoped

---

## ❓ FAQ
- Why not Prophet? You can plug it in; baseline keeps dependencies light.
- Are policy effects causal? No — interpret as scenario modeling.
- Can I host this? Yes — Streamlit Cloud or any server that runs Python.
- Is data realtime? World Bank data updates on their cadence.

---

## 🚧 Roadmap
- Prophet/AutoARIMA option
- Richer shocks (regional propagation)
- Per-country policy targeting
- Advanced uploads (schema mapping, joins)
- Narrative AI summaries per country
- PWA packaging and mobile layout

---

## 🧭 Ethics & Responsible Use
- This tool is for exploration and education; it is not a policy oracle
- Be mindful of data gaps/biases; triangulate with multiple sources
- Keep humans in the loop for decisions impacting lives

---

## 🧑‍🎓 Who Is This For?
- Students learning about inequality and policy
- NGOs and journalists seeking visual evidence
- Researchers exploring cross-country relationships
- Policy analysts crafting scenario narratives

---

## 📸 Screenshots (Add Yours!)
- Overview page with hero + KPIs
- World map colored by Gini
- Policy simulator trend lines to 2050
- Forecast chart with scenario overlays

---

## ❤️ Acknowledgments
- World Bank, UNDP, WHO for open data
- Natural Earth for beautiful basemaps
- Streamlit/Plotly communities for dev tools

---

## ✉️ Contact
- Maintainer: AmirHosseinRasti
- Issues and feature requests: GitHub Issues
- Contributions welcome!

---

## 🧩 Appendix: Indicator Codes
- GDP per capita — `NY.GDP.PCAP.KD`
- Gini — `SI.POV.GINI`
- School enrollment (primary, gross) — `SE.PRM.ENRR`
- Life expectancy — `SP.DYN.LE00.IN`
- Hospital beds — `SH.MED.BEDS.ZS`
- Infant mortality — `SP.DYN.IMRT.IN`
- CO₂ per capita — `EN.ATM.CO2E.PC`

---

## 🚀 Run Locally (Full)
```bash
python -m venv venv
# (Optional) Activate venv
pip install -U pip wheel
pip install streamlit pandas plotly scikit-learn requests numpy
streamlit run app.py
```

---

## 🧵 Changelog (Excerpt)
- v0.1 — Initial public preview: Map, Simulator, Forecasts, Uploads, Report

---

## 🏁 Final Notes
If you found GIV helpful, consider sharing it with classmates, NGOs, or civic groups. Your feedback drives the roadmap. 🌟
