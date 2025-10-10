## NutriMap Rwanda

### Purpose
NutriMap Rwanda fights hidden hunger by mapping high‑risk districts, showing trends, and surfacing data‑driven actions. It supports government, NGOs, schools, and families with clear insights and practical guidance.

### Stakeholders and Uses
- **Government & Policymakers**: Identify hotspots, plan interventions, monitor progress.
- **NGOs & Partners (UNICEF/FAO/WFP)**: Target resources, track impact.
- **Schools & Communities**: Raise awareness, apply local actions (gardens, diversified diets).
- **Youth & Parents**: Receive simple nutrition tips via SMS/chatbot.

### Current App (Dash)
- Single‑page Dash app with tabs: 
  - **🧒 Child Nutrition & Health**: KPIs, top‑districts, trend, province comparison.
  - **🤰 Maternal Health**: Proxies from Vitamin A, Immunization, Mother's education heatmap.
  - **💉 Immunization & Disease**: Coverage comparisons, lowest districts, national trend.
  - **💰 Socioeconomic Factors**: Poverty vs stunting, WASH, food insecurity.
  - **📊 Performance & Rankings**: Composite Health Score, best/worst, distribution.
  - **📋 Policy Recommendations**: Urgent/Success/Interventions cards, provincial summary, action plan, engagement ideas.

### Data
- Source file: `rwanda_master_dataset.csv` (placed in project root).
- Minimum required columns (case‑sensitive):
  - `Year`, `Province`, `District`
  - `Stunting %`, `Wasting %`, `Underweight %`, `Overweight %`
  - `Anemia %`, `Vitamin A %`, `Immunization %`
  - `Poverty_Rate %` (auto‑mapped from `Poverty headcount (%)` if present)
  - `Access_Clean_Water_pct` (auto‑mapped from `Access to Clean Water (%)`)
  - `Access_Sanitation_pct` (auto‑mapped from `Access to Sanitation (%)`)
  - `Food_Insecurity_pct`, `Dietary_Diversity_Score`

### Color Palette (UI)
- **Primary Green** `#4CAF50` – health, agriculture, positive outcomes
- **Primary Blue** `#1976D2` – economy, policy, trust
- **Neutral Gray** `#9E9E9E` / background `#F5F5F5`
- **Highlight Orange** `#FF5722` and **Red** `#F44336` – alerts, risks, hotspots

Page accents:
- Nutrition & Health → Green (main) + Red (risk)
- Agriculture & Food → Green (main) + Orange (yields/prices)
- Poverty & Economy → Blue (main) + Orange (contrast)
- Health & Interventions → Blue + Green
- Predictions & Risks → Blue/Green core with Purple/Orange accents
- Policy & Action → Green + Blue

### Run Locally
1. Activate your Python environment.
2. Install requirements (typical packages):
   - dash, plotly, pandas, numpy
   - Example: `pip install dash plotly pandas numpy`
3. Ensure `rwanda_master_dataset.csv` is in the project root.
4. Run the app:
   - `python apps.py`
5. Open your browser at `http://localhost:8050`.

### Current Behavior of Filters (important)
- Filters: Year, Province, District.
- Child Nutrition & Health (page 1):
  - KPIs and province comparison update with current filters (year/province/district).
  - Trend chart respects province/district selections but ignores the year filter to show the full time series of the selection.
- Other tabs are being progressively aligned to respect filters; some visuals (e.g., national trends) may intentionally remain national.

### Composite Health Score (Performance/Recommendations)
When ANC data is unavailable, the app uses a rebalanced score:
```
Health_Score = (100 - Stunting%) * 0.30
             + (100 - Wasting%) * 0.15
             + Immunization% * 0.20
             + Access_Clean_Water_pct * 0.20
             + Access_Sanitation_pct * 0.15
```

### Roadmap
- Add district choropleth (GeoJSON) and drill‑downs.
- Train simple 2–3 year forecasts per district, with uncertainty bands.
- Integrate SMS/WhatsApp tips (provider: TBD).
- Add intervention impact scenarios and cost‑benefit view.
- Deployment and role‑based access.

### Notes
- A Streamlit prototype (`app.py`) exists, but the project is standardizing on Dash (`apps.py`).
- If you rename columns, update mappings in `load_data()` in `apps.py`.


