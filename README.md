# Nassau Candy — Product Profitability & Margin Dashboard

## What's included
- `app.py` — the full Streamlit dashboard
- `Nassau_Candy_Distributor.csv` — the order-level dataset (loaded automatically)
- `requirements.txt` — Python dependencies

## Run it
```bash
pip install -r requirements.txt
streamlit run app.py
```
This opens the dashboard in your browser at `http://localhost:8501`.

If you'd rather point it at a different/updated CSV, use the **"Upload order data"**
control in the sidebar — no code changes needed.

## What's inside
- **KPI strip**: total sales, gross profit, overall margin %, units, order count
- **Product Profitability** tab: margin leaderboard, profit-contribution chart,
  automatic flags for high-profit/high-margin vs. high-sales/low-margin products
- **Division Performance** tab: revenue vs. profit by division, margin distribution,
  best/worst division callouts
- **Cost vs Margin Diagnostics** tab: cost/sales scatter, cost-to-sales vs. margin
  risk map, flagged products needing repricing/renegotiation/discontinuation review
- **Profit Concentration (Pareto)** tab: 80/20 analysis for revenue or profit,
  state-level dependency check
- **Factory & Logistics** tab: maps the 5 factories, links product sourcing to
  division margin performance, ship-mode mix

## Filters (sidebar)
- Order date range
- Division multi-select
- Minimum gross margin % slider
- Product name search
- Region multi-select

## Data cleaning applied automatically
- Parses `Order Date` / `Ship Date` (dd-mm-yyyy)
- Coerces Sales/Units/Gross Profit/Cost to numeric
- Drops rows with missing dates or non-numeric financials
- Drops zero/negative Sales or zero Units
- Trims/standardizes Division, Product Name, Region text
- A sidebar note shows how many rows were removed (0 on the current dataset —
  it's already clean)

## Next steps
Say the word if you'd like:
1. The EDA research paper / write-up
2. An executive summary for stakeholders
3. Any dashboard tweaks (extra KPIs, different chart types, export buttons, etc.)
