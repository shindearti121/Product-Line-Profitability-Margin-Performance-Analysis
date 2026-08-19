"""
Nassau Candy Distributor — Product Line Profitability & Margin Performance Dashboard
--------------------------------------------------------------------------------------
Run locally with:
    pip install -r requirements.txt
    streamlit run app.py

Expects Nassau_Candy_Distributor.csv in the same folder (or upload it via the sidebar).
"""

import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ------------------------------------------------------------------
# Page config
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Nassau Candy | Profitability & Margin Dashboard",
    page_icon="🍬",
    layout="wide",
)

# ------------------------------------------------------------------
# Static reference data (from project brief)
# ------------------------------------------------------------------
FACTORIES = pd.DataFrame([
    {"Factory": "Lot's O' Nuts",     "Latitude": 32.881893, "Longitude": -111.768036},
    {"Factory": "Wicked Choccy's",   "Latitude": 32.076176, "Longitude": -81.088371},
    {"Factory": "Sugar Shack",       "Latitude": 48.119140, "Longitude": -96.181150},
    {"Factory": "Secret Factory",    "Latitude": 41.446333, "Longitude": -90.565487},
    {"Factory": "The Other Factory", "Latitude": 35.117500, "Longitude": -89.971107},
])

PRODUCT_FACTORY = {
    "Wonka Bar - Nutty Crunch Surprise": "Lot's O' Nuts",
    "Wonka Bar - Fudge Mallows": "Lot's O' Nuts",
    "Wonka Bar -Scrumdiddlyumptious": "Lot's O' Nuts",
    "Wonka Bar - Milk Chocolate": "Wicked Choccy's",
    "Wonka Bar - Triple Dazzle Caramel": "Wicked Choccy's",
    "Laffy Taffy": "Sugar Shack",
    "SweeTARTS": "Sugar Shack",
    "Nerds": "Sugar Shack",
    "Fun Dip": "Sugar Shack",
    "Fizzy Lifting Drinks": "Sugar Shack",
    "Everlasting Gobstopper": "Secret Factory",
    "Hair Toffee": "The Other Factory",
    "Lickable Wallpaper": "Secret Factory",
    "Wonka Gum": "Secret Factory",
    "Kazookles": "The Other Factory",
}

# ------------------------------------------------------------------
# Data loading & cleaning
# ------------------------------------------------------------------
@st.cache_data
def load_data(file) -> pd.DataFrame:
    df = pd.read_csv(file)

    # Standardize labels
    df["Division"] = df["Division"].astype(str).str.strip()
    df["Product Name"] = df["Product Name"].astype(str).str.strip()
    df["Region"] = df["Region"].astype(str).str.strip()

    # Parse dates (dd-mm-yyyy)
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="%d-%m-%Y", errors="coerce")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="%d-%m-%Y", errors="coerce")

    # Validate numerics
    for col in ["Sales", "Units", "Gross Profit", "Cost"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Drop invalid rows: missing dates, zero/negative sales, missing units
    before = len(df)
    df = df.dropna(subset=["Order Date", "Sales", "Units", "Gross Profit", "Cost"])
    df = df[(df["Sales"] > 0) & (df["Units"] > 0)]
    removed = before - len(df)

    # Derived metrics
    df["Gross Margin %"] = np.where(df["Sales"] > 0, df["Gross Profit"] / df["Sales"] * 100, np.nan)
    df["Profit per Unit"] = np.where(df["Units"] > 0, df["Gross Profit"] / df["Units"], np.nan)
    df["Factory"] = df["Product Name"].map(PRODUCT_FACTORY).fillna("Unassigned")

    df.attrs["rows_removed"] = removed
    return df


st.sidebar.title("🍬 Nassau Candy")
st.sidebar.caption("Product Line Profitability & Margin Performance")

default_path = Path(__file__).parent / "Nassau_Candy_Distributor.csv"
uploaded = st.sidebar.file_uploader("Upload order data (CSV)", type="csv")

if uploaded is not None:
    raw_df = load_data(uploaded)
elif default_path.exists():
    raw_df = load_data(default_path)
else:
    st.warning("Upload the Nassau Candy CSV to begin.")
    st.stop()

if raw_df.attrs.get("rows_removed"):
    st.sidebar.info(f"🧹 Cleaned data: removed {raw_df.attrs['rows_removed']} invalid rows.")

# ------------------------------------------------------------------
# Sidebar filters
# ------------------------------------------------------------------
st.sidebar.header("Filters")

min_date, max_date = raw_df["Order Date"].min().date(), raw_df["Order Date"].max().date()
date_range = st.sidebar.date_input(
    "Order date range", value=(min_date, max_date), min_value=min_date, max_value=max_date
)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

divisions = sorted(raw_df["Division"].unique())
selected_divisions = st.sidebar.multiselect("Division", divisions, default=divisions)

margin_threshold = st.sidebar.slider(
    "Minimum Gross Margin %", min_value=0, max_value=100, value=0, step=1,
    help="Filter to products/orders at or above this margin."
)

product_search = st.sidebar.text_input("Product search", placeholder="e.g. Gobstopper")

region_filter = st.sidebar.multiselect("Region", sorted(raw_df["Region"].unique()), default=sorted(raw_df["Region"].unique()))

# Apply filters
df = raw_df[
    (raw_df["Order Date"].dt.date >= start_date)
    & (raw_df["Order Date"].dt.date <= end_date)
    & (raw_df["Division"].isin(selected_divisions))
    & (raw_df["Gross Margin %"] >= margin_threshold)
    & (raw_df["Region"].isin(region_filter))
]
if product_search:
    df = df[df["Product Name"].str.contains(product_search, case=False, na=False)]

if df.empty:
    st.error("No records match the current filters. Try widening your filter selection.")
    st.stop()

# ------------------------------------------------------------------
# Top-line KPIs
# ------------------------------------------------------------------
st.title("Product Line Profitability & Margin Performance")
st.caption("Nassau Candy Distributor — Executive Analytics Dashboard")

total_sales = df["Sales"].sum()
total_profit = df["Gross Profit"].sum()
total_cost = df["Cost"].sum()
total_units = df["Units"].sum()
avg_margin = total_profit / total_sales * 100 if total_sales else 0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Sales", f"${total_sales:,.0f}")
k2.metric("Total Gross Profit", f"${total_profit:,.0f}")
k3.metric("Overall Margin %", f"{avg_margin:.1f}%")
k4.metric("Total Units Sold", f"{total_units:,.0f}")
k5.metric("Orders", f"{len(df):,}")

st.divider()

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📦 Product Profitability",
    "🏭 Division Performance",
    "🎯 Cost vs Margin Diagnostics",
    "📊 Profit Concentration (Pareto)",
    "🗺️ Factory & Logistics",
])

# ------------------------------------------------------------------
# TAB 1 — Product Profitability Overview
# ------------------------------------------------------------------
with tab1:
    st.subheader("Product-Level Margin Leaderboard")

    prod = df.groupby("Product Name").agg(
        Division=("Division", "first"),
        Total_Sales=("Sales", "sum"),
        Total_Profit=("Gross Profit", "sum"),
        Total_Cost=("Cost", "sum"),
        Total_Units=("Units", "sum"),
        Orders=("Order Date", "count"),
    ).reset_index()
    prod["Gross Margin %"] = prod["Total_Profit"] / prod["Total_Sales"] * 100
    prod["Profit per Unit"] = prod["Total_Profit"] / prod["Total_Units"]
    prod["Revenue Contribution %"] = prod["Total_Sales"] / total_sales * 100
    prod["Profit Contribution %"] = prod["Total_Profit"] / total_profit * 100
    prod = prod.sort_values("Total_Profit", ascending=False)

    sort_by = st.radio("Rank by:", ["Gross Profit", "Gross Margin %", "Revenue Contribution %"], horizontal=True)
    sort_col = {"Gross Profit": "Total_Profit", "Gross Margin %": "Gross Margin %",
                "Revenue Contribution %": "Revenue Contribution %"}[sort_by]
    prod_sorted = prod.sort_values(sort_col, ascending=False)

    st.dataframe(
        prod_sorted.rename(columns={
            "Total_Sales": "Sales ($)", "Total_Profit": "Gross Profit ($)",
            "Total_Cost": "Cost ($)", "Total_Units": "Units",
        }).style.format({
            "Sales ($)": "${:,.0f}", "Gross Profit ($)": "${:,.0f}", "Cost ($)": "${:,.0f}",
            "Gross Margin %": "{:.1f}%", "Profit per Unit": "${:.2f}",
            "Revenue Contribution %": "{:.1f}%", "Profit Contribution %": "{:.1f}%",
        }),
        use_container_width=True, height=380,
    )

    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(prod_sorted, x="Product Name", y="Gross Margin %", color="Division",
                     title="Gross Margin % by Product", text_auto=".1f")
        fig.update_layout(xaxis_tickangle=-40)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig2 = px.pie(prod_sorted, names="Product Name", values="Total_Profit",
                       title="Profit Contribution by Product", hole=0.4)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("##### Segment flags")
    high_sales_low_margin = prod_sorted[
        (prod_sorted["Revenue Contribution %"] > prod_sorted["Revenue Contribution %"].median())
        & (prod_sorted["Gross Margin %"] < prod_sorted["Gross Margin %"].median())
    ]
    high_profit_high_margin = prod_sorted[
        (prod_sorted["Profit Contribution %"] > prod_sorted["Profit Contribution %"].median())
        & (prod_sorted["Gross Margin %"] > prod_sorted["Gross Margin %"].median())
    ]
    fc1, fc2 = st.columns(2)
    with fc1:
        st.success(f"⭐ High-profit / high-margin products: {', '.join(high_profit_high_margin['Product Name']) or 'None'}")
    with fc2:
        st.warning(f"⚠️ High-sales / low-margin products (margin risk): {', '.join(high_sales_low_margin['Product Name']) or 'None'}")

# ------------------------------------------------------------------
# TAB 2 — Division Performance
# ------------------------------------------------------------------
with tab2:
    st.subheader("Division Performance Dashboard")

    div = df.groupby("Division").agg(
        Total_Sales=("Sales", "sum"),
        Total_Profit=("Gross Profit", "sum"),
        Total_Cost=("Cost", "sum"),
        Total_Units=("Units", "sum"),
        Orders=("Order Date", "count"),
    ).reset_index()
    div["Gross Margin %"] = div["Total_Profit"] / div["Total_Sales"] * 100

    c1, c2 = st.columns(2)
    with c1:
        fig = go.Figure()
        fig.add_bar(x=div["Division"], y=div["Total_Sales"], name="Revenue")
        fig.add_bar(x=div["Division"], y=div["Total_Profit"], name="Gross Profit")
        fig.update_layout(title="Revenue vs Profit by Division", barmode="group")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig2 = px.bar(div.sort_values("Gross Margin %"), x="Division", y="Gross Margin %",
                       title="Average Gross Margin % by Division", text_auto=".1f", color="Gross Margin %",
                       color_continuous_scale="RdYlGn")
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("##### Margin distribution within each division (order-level)")
    fig3 = px.box(df, x="Division", y="Gross Margin %", color="Division", points="outliers",
                   title="Order-Level Margin Spread by Division")
    st.plotly_chart(fig3, use_container_width=True)

    st.dataframe(
        div.rename(columns={"Total_Sales": "Sales ($)", "Total_Profit": "Gross Profit ($)",
                             "Total_Cost": "Cost ($)", "Total_Units": "Units"})
           .style.format({"Sales ($)": "${:,.0f}", "Gross Profit ($)": "${:,.0f}",
                           "Cost ($)": "${:,.0f}", "Gross Margin %": "{:.1f}%"}),
        use_container_width=True,
    )

    best_div = div.loc[div["Gross Margin %"].idxmax(), "Division"]
    worst_div = div.loc[div["Gross Margin %"].idxmin(), "Division"]
    st.info(f"💡 **{best_div}** shows the strongest financial efficiency (highest margin). "
            f"**{worst_div}** shows the greatest structural margin pressure (lowest margin).")

# ------------------------------------------------------------------
# TAB 3 — Cost vs Margin Diagnostics
# ------------------------------------------------------------------
with tab3:
    st.subheader("Cost Structure Diagnostics")

    fig = px.scatter(
        df, x="Cost", y="Sales", color="Division", size="Units", hover_name="Product Name",
        hover_data={"Gross Margin %": ":.1f"}, title="Cost vs Sales — Order-Level Scatter",
        opacity=0.6,
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("##### Product-level cost efficiency")
    prod_cost = df.groupby("Product Name").agg(
        Total_Sales=("Sales", "sum"), Total_Cost=("Cost", "sum"), Total_Profit=("Gross Profit", "sum"),
    ).reset_index()
    prod_cost["Gross Margin %"] = prod_cost["Total_Profit"] / prod_cost["Total_Sales"] * 100
    prod_cost["Cost-to-Sales Ratio"] = prod_cost["Total_Cost"] / prod_cost["Total_Sales"]

    fig2 = px.scatter(
        prod_cost, x="Cost-to-Sales Ratio", y="Gross Margin %", text="Product Name",
        size="Total_Sales", title="Margin Risk Map: Cost-to-Sales Ratio vs Gross Margin %",
        color="Gross Margin %", color_continuous_scale="RdYlGn",
    )
    fig2.update_traces(textposition="top center")
    fig2.add_hline(y=prod_cost["Gross Margin %"].median(), line_dash="dot",
                    annotation_text="Median margin")
    st.plotly_chart(fig2, use_container_width=True)

    risk_flags = prod_cost[
        (prod_cost["Cost-to-Sales Ratio"] > prod_cost["Cost-to-Sales Ratio"].median())
        & (prod_cost["Gross Margin %"] < prod_cost["Gross Margin %"].median())
    ].sort_values("Gross Margin %")

    st.markdown("##### 🚩 Products flagged for review (cost-heavy, margin-poor)")
    if risk_flags.empty:
        st.write("No products currently meet the risk-flag criteria under this filter set.")
    else:
        st.dataframe(
            risk_flags[["Product Name", "Total_Sales", "Total_Cost", "Gross Margin %", "Cost-to-Sales Ratio"]]
            .rename(columns={"Total_Sales": "Sales ($)", "Total_Cost": "Cost ($)"})
            .style.format({"Sales ($)": "${:,.0f}", "Cost ($)": "${:,.0f}",
                            "Gross Margin %": "{:.1f}%", "Cost-to-Sales Ratio": "{:.2f}"}),
            use_container_width=True,
        )
        st.caption("Recommendation: consider repricing, cost renegotiation with the supplying factory, "
                   "or a discontinuation review for flagged products.")

# ------------------------------------------------------------------
# TAB 4 — Profit Concentration (Pareto)
# ------------------------------------------------------------------
with tab4:
    st.subheader("Profit Concentration (Pareto) Analysis")

    pareto_metric = st.radio("Analyze concentration of:", ["Revenue", "Profit"], horizontal=True)
    metric_col = "Sales" if pareto_metric == "Revenue" else "Gross Profit"

    agg = df.groupby("Product Name")[metric_col].sum().sort_values(ascending=False).reset_index()
    agg["Cumulative %"] = agg[metric_col].cumsum() / agg[metric_col].sum() * 100
    n_products_80 = (agg["Cumulative %"] <= 80).sum() + 1
    n_products_80 = min(n_products_80, len(agg))

    fig = go.Figure()
    fig.add_bar(x=agg["Product Name"], y=agg[metric_col], name=metric_col)
    fig.add_trace(go.Scatter(x=agg["Product Name"], y=agg["Cumulative %"], name="Cumulative %",
                              yaxis="y2", mode="lines+markers", line=dict(color="firebrick")))
    fig.add_hline(y=80, line_dash="dot", yref="y2", annotation_text="80% line")
    fig.update_layout(
        title=f"Pareto Chart — Product Contribution to Total {pareto_metric}",
        yaxis=dict(title=metric_col),
        yaxis2=dict(title="Cumulative %", overlaying="y", side="right", range=[0, 110]),
        xaxis_tickangle=-40,
    )
    st.plotly_chart(fig, use_container_width=True)

    st.info(f"📌 **{n_products_80} of {len(agg)} products** ({n_products_80/len(agg)*100:.0f}%) "
            f"generate ~80% of total {pareto_metric.lower()} — a concentration/dependency risk if those "
            f"products face supply, pricing, or demand shocks.")

    st.markdown("##### State-level dependency")
    state_agg = df.groupby("State/Province")[metric_col].sum().sort_values(ascending=False).reset_index()
    top_n = st.slider("Show top N states", 5, min(20, len(state_agg)), min(10, len(state_agg)))
    fig3 = px.bar(state_agg.head(top_n), x="State/Province", y=metric_col,
                  title=f"Top States by {pareto_metric}")
    st.plotly_chart(fig3, use_container_width=True)

    state_share_top3 = state_agg.head(3)[metric_col].sum() / state_agg[metric_col].sum() * 100
    st.warning(f"⚠️ Top 3 states account for **{state_share_top3:.0f}%** of total {pareto_metric.lower()} "
               f"— indicating potential geographic over-dependency.")

# ------------------------------------------------------------------
# TAB 5 — Factory & Logistics
# ------------------------------------------------------------------
with tab5:
    st.subheader("Factory & Logistics Context")
    st.caption("Products are supplied by five factories. This view links product profitability back to sourcing.")

    factory_perf = df.groupby("Factory").agg(
        Total_Sales=("Sales", "sum"), Total_Profit=("Gross Profit", "sum"), Orders=("Order Date", "count"),
    ).reset_index()
    factory_perf["Gross Margin %"] = factory_perf["Total_Profit"] / factory_perf["Total_Sales"] * 100
    factory_perf = factory_perf.merge(FACTORIES, on="Factory", how="left")

    fig = px.scatter_geo(
        factory_perf.dropna(subset=["Latitude", "Longitude"]),
        lat="Latitude", lon="Longitude", size="Total_Sales", color="Gross Margin %",
        hover_name="Factory", scope="usa", title="Factory Locations — Sized by Sales, Colored by Margin %",
        color_continuous_scale="RdYlGn",
    )
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        factory_perf[["Factory", "Total_Sales", "Total_Profit", "Gross Margin %", "Orders"]]
        .rename(columns={"Total_Sales": "Sales ($)", "Total_Profit": "Gross Profit ($)"})
        .style.format({"Sales ($)": "${:,.0f}", "Gross Profit ($)": "${:,.0f}", "Gross Margin %": "{:.1f}%"}),
        use_container_width=True,
    )

    st.markdown("##### Ship mode mix")
    ship_mix = df["Ship Mode"].value_counts(normalize=True).mul(100).round(1).reset_index()
    ship_mix.columns = ["Ship Mode", "Share %"]
    fig2 = px.bar(ship_mix, x="Ship Mode", y="Share %", title="Order Share by Ship Mode")
    st.plotly_chart(fig2, use_container_width=True)

st.divider()
st.caption("Nassau Candy Distributor · Product Line Profitability & Margin Performance Analysis · Built with Streamlit")
