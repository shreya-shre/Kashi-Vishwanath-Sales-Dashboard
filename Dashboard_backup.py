import streamlit as st
import pandas as pd
import plotly.express as px

# =========================
# PAGE SETTINGS
# =========================
st.set_page_config(
    page_title="Kashi Vishwanath Sales Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================
# DARK + GLASSMORPHISM + NEON CSS
# =========================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:wght@600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root {
    --ink: #0B1B1F;
    --muted: #52616B;
    --accent: #1F7A8C;
    --accent-2: #FFB703;
    --card-bg: rgba(255, 255, 255, 0.75);
    --glass-border: rgba(15, 40, 50, 0.12);
}

.stApp {
    background: radial-gradient(1200px 600px at 10% -10%, #FFE7C7 0%, rgba(255, 231, 199, 0) 60%),
                radial-gradient(900px 500px at 110% 10%, #CBE8F6 0%, rgba(203, 232, 246, 0) 60%),
                linear-gradient(180deg, #F8F4EE 0%, #F3F6F8 100%);
    color: var(--ink);
    font-family: 'Plus Jakarta Sans', sans-serif;
}

/* ===== DASHBOARD TITLE ===== */
.dashboard-title {
    font-family: 'Fraunces', serif;
    font-size: 44px;
    font-weight: 800;
    text-align: center;
    letter-spacing: 0.5px;
    color: var(--ink);
    margin-bottom: 4px;
}

.dashboard-subtitle {
    text-align: center;
    color: var(--muted);
    font-size: 15px;
    margin-bottom: 18px;
}

/* ===== KPI CARDS ===== */
.kpi-card {
    background: var(--card-bg);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border-radius: 18px;
    padding: 18px 16px;
    border: 1px solid var(--glass-border);
    box-shadow: 0 12px 30px rgba(11, 27, 31, 0.12);
}

.kpi-label {
    font-size: 12px;
    letter-spacing: 0.4px;
    text-transform: uppercase;
    color: var(--muted);
}

.kpi-value {
    font-size: 26px;
    font-weight: 700;
    color: var(--ink);
    margin: 6px 0 4px 0;
}

.kpi-delta {
    font-size: 13px;
    font-weight: 600;
    color: var(--accent);
}

.kpi-note {
    font-size: 12px;
    color: var(--muted);
}

/* ===== SECTION LABELS ===== */
.section-note {
    color: var(--muted);
    font-size: 13px;
    margin-bottom: 10px;
}

/* ===== DIVIDER ===== */
hr {
    border: none;
    height: 1px;
    background: rgba(11, 27, 31, 0.08);
}
</style>
""", unsafe_allow_html=True)

# =========================
# LOAD DATA
# =========================
df = pd.read_csv("Kashi Vishwanath Data GM.csv")

numeric_cols = ["Quantity", "(Alt. Units)", "Rate", "Value"]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

df = df.drop_duplicates()

month_dt = pd.to_datetime(df["Month"], errors="coerce", dayfirst=True)
if month_dt.notna().any():
    df["Month_dt"] = month_dt
    month_order = (
        df[["Month", "Month_dt"]]
        .dropna()
        .drop_duplicates()
        .sort_values("Month_dt")["Month"]
        .tolist()
    )
else:
    month_order = sorted(df["Month"].unique())

# =========================
# SIDEBAR FILTERS
# =========================
st.sidebar.header("Filters")

month = st.sidebar.selectbox(
    "Month",
    ["All Months"] + month_order
)

products = st.sidebar.multiselect(
    "Products",
    sorted(df["Finished Products"].unique()),
    default=sorted(df["Finished Products"].unique())
)

top_n = st.sidebar.slider("Top N Products", min_value=3, max_value=10, value=5)

filtered_df = df[df["Finished Products"].isin(products)]
if month != "All Months":
    filtered_df = filtered_df[filtered_df["Month"] == month]

# =========================
# TITLE
# =========================
st.markdown("""
<div class="dashboard-title">
    Kashi Vishwanath Sales Dashboard
</div>
<div class="dashboard-subtitle">
    Clean, readable, and insight-first analytics for product performance
</div>
<hr>
""", unsafe_allow_html=True)

# =========================
# KPI SECTION
# =========================
def format_money(value):
    if value >= 1_000_000:
        return f"₹ {value / 1_000_000:.2f}M"
    if value >= 100_000:
        return f"₹ {value / 100_000:.2f}L"
    return f"₹ {value:,.0f}"


def format_int(value):
    return f"{value:,.0f}"


total_sales = filtered_df["Value"].sum()
total_qty = filtered_df["Quantity"].sum()
avg_rate = (total_sales / total_qty) if total_qty > 0 else filtered_df["Rate"].mean()
value_per_packet = (total_sales / total_qty) if total_qty > 0 else 0
active_products = filtered_df["Finished Products"].nunique()

top_product = (
    filtered_df.groupby("Finished Products")["Value"].sum().sort_values(ascending=False)
)
top_product_name = top_product.index[0] if not top_product.empty else "-"

monthly_all = df.groupby("Month", as_index=False)["Value"].sum()
if "Month_dt" in df.columns:
    monthly_all = (
        monthly_all.merge(
            df[["Month", "Month_dt"]].dropna().drop_duplicates(),
            on="Month",
            how="left"
        )
        .sort_values("Month_dt")
    )
else:
    monthly_all = monthly_all.sort_values("Month")

mom_delta_text = ""
if not monthly_all.empty:
    last_idx = -1
    last_month_value = monthly_all.iloc[last_idx]["Value"]
    prev_month_value = monthly_all.iloc[last_idx - 1]["Value"] if len(monthly_all) > 1 else None
    if prev_month_value is not None and prev_month_value != 0:
        delta_pct = ((last_month_value - prev_month_value) / prev_month_value) * 100
        mom_delta_text = f"{delta_pct:+.1f}% vs prev month"

cards = st.columns(5)
cards[0].markdown(
    f"""
    <div class='kpi-card'>
        <div class='kpi-label'>Total Sales</div>
        <div class='kpi-value'>{format_money(total_sales)}</div>
        <div class='kpi-note'>Filtered scope</div>
    </div>
    """,
    unsafe_allow_html=True
)
cards[1].markdown(
    f"""
    <div class='kpi-card'>
        <div class='kpi-label'>Packets Sold</div>
        <div class='kpi-value'>{format_int(total_qty)}</div>
        <div class='kpi-note'>Total quantity</div>
    </div>
    """,
    unsafe_allow_html=True
)
cards[2].markdown(
    f"""
    <div class='kpi-card'>
        <div class='kpi-label'>Avg Price / Packet</div>
        <div class='kpi-value'>₹ {avg_rate:,.2f}</div>
        <div class='kpi-note'>Weighted by quantity</div>
    </div>
    """,
    unsafe_allow_html=True
)
cards[3].markdown(
    f"""
    <div class='kpi-card'>
        <div class='kpi-label'>Value per Packet</div>
        <div class='kpi-value'>₹ {value_per_packet:,.2f}</div>
        <div class='kpi-note'>Efficiency signal</div>
    </div>
    """,
    unsafe_allow_html=True
)
cards[4].markdown(
    f"""
    <div class='kpi-card'>
        <div class='kpi-label'>Top Product</div>
        <div class='kpi-value'>{top_product_name}</div>
        <div class='kpi-delta'>{mom_delta_text}</div>
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown("<hr>", unsafe_allow_html=True)

# =========================
# TOP PRODUCTS BY VALUE
# =========================
st.subheader("Top Products by Sales Value")

top_products = (
    filtered_df.groupby("Finished Products")["Value"]
    .sum()
    .sort_values(ascending=False)
    .head(top_n)
    .reset_index()
)

fig_bar = px.bar(
    top_products,
    x="Finished Products",
    y="Value",
    text="Value",
    color="Finished Products",
    template="plotly_white",
    labels={"Value": "Sales Value (₹)"},
    color_discrete_sequence=px.colors.qualitative.Safe
)
fig_bar.update_traces(texttemplate="₹%{text:,.0f}", textposition="outside")
fig_bar.update_layout(showlegend=False)

fig_pie = px.pie(
    top_products,
    names="Finished Products",
    values="Value",
    hole=0.45,
    template="plotly_white",
    color_discrete_sequence=px.colors.qualitative.Safe
)
fig_pie.update_traces(textinfo="percent+label")

top_share = (top_products["Value"].sum() / total_sales) * 100 if total_sales > 0 else 0
leader_name = top_products.iloc[0]["Finished Products"] if not top_products.empty else "-"
leader_value = top_products.iloc[0]["Value"] if not top_products.empty else 0

c1, c2 = st.columns(2)
c1.plotly_chart(fig_bar, use_container_width=True)
c2.plotly_chart(fig_pie, use_container_width=True)
st.markdown(
    f"<div class='section-note'>Top {top_n} products contribute {top_share:.1f}% of sales; "
    f"leader is <b>{leader_name}</b> at {format_money(leader_value)}.</div>",
    unsafe_allow_html=True
)

st.markdown("<hr>", unsafe_allow_html=True)

# =========================
# PRODUCT PERFORMANCE
# =========================
st.subheader("Product Performance Overview")

fig_scatter = px.scatter(
    filtered_df,
    x="Quantity",
    y="Value",
    size="Value",
    color="Finished Products",
    template="plotly_white",
    labels={"Quantity": "Packets Sold", "Value": "Sales Value (₹)"},
    color_discrete_sequence=px.colors.qualitative.Safe
)

fig_bubble = px.scatter(
    filtered_df,
    x="Rate",
    y="Value",
    size="Quantity",
    color="Finished Products",
    template="plotly_white",
    labels={"Rate": "Rate per Packet (₹)", "Value": "Sales Value (₹)"},
    color_discrete_sequence=px.colors.qualitative.Safe
)

qty_value_corr = (
    filtered_df[["Quantity", "Value"]].corr().iloc[0, 1]
    if len(filtered_df) > 1 else 0
)

c1, c2 = st.columns(2)
c1.plotly_chart(fig_scatter, use_container_width=True)
c2.plotly_chart(fig_bubble, use_container_width=True)
st.markdown(
    f"<div class='section-note'>Quantity vs value correlation: {qty_value_corr:.2f}. "
    "Bubbles highlight high-value products at different price points.</div>",
    unsafe_allow_html=True
)

st.markdown("<hr>", unsafe_allow_html=True)

# =========================
# SALES EFFICIENCY
# =========================
st.subheader("Sales Efficiency by Product (Value per Packet)")

eff_df = (
    filtered_df.groupby("Finished Products")
    .agg(
        Total_Value=("Value", "sum"),
        Packets=("Quantity", "sum")
    )
    .reset_index()
)

eff_df = eff_df[eff_df["Packets"] > 0]
eff_df["Value_per_Packet"] = eff_df["Total_Value"] / eff_df["Packets"]

top_eff = eff_df.sort_values("Value_per_Packet", ascending=False).head(10)

fig_eff = px.bar(
    top_eff,
    x="Value_per_Packet",
    y="Finished Products",
    orientation="h",
    color="Value_per_Packet",
    template="plotly_white",
    labels={"Value_per_Packet": "₹ per Packet"},
    color_continuous_scale=px.colors.sequential.Tealgrn
)

fig_eff.update_traces(
    hovertemplate=
    "<b>%{y}</b><br>"
    "₹ per Packet: ₹ %{x:,.2f}<br>"
    "📦 Packets Sold: %{customdata[0]:,.0f}<br>"
    "💰 Total Sales: ₹ %{customdata[1]:,.2f}"
    "<extra></extra>",
    customdata=top_eff[["Packets", "Total_Value"]].values
)

st.plotly_chart(fig_eff, use_container_width=True)
if not top_eff.empty:
    best_eff = top_eff.iloc[0]
    st.markdown(
        f"<div class='section-note'>Best efficiency: <b>{best_eff['Finished Products']}</b> "
        f"at ₹ {best_eff['Value_per_Packet']:,.2f} per packet.</div>",
        unsafe_allow_html=True
    )

st.markdown("<hr>", unsafe_allow_html=True)

# =========================
# MONTHLY TREND + FORECAST
# =========================
st.subheader("Monthly Sales Trend & Forecast")

monthly = df.groupby("Month", as_index=False)["Value"].sum()
if "Month_dt" in df.columns:
    monthly = (
        monthly.merge(
            df[["Month", "Month_dt"]].dropna().drop_duplicates(),
            on="Month",
            how="left"
        )
        .sort_values("Month_dt")
    )
else:
    monthly = monthly.sort_values("Month")

monthly["Moving_Avg"] = monthly["Value"].rolling(3).mean()

forecast_value = monthly["Moving_Avg"].iloc[-1] if monthly["Moving_Avg"].notna().any() else monthly["Value"].iloc[-1]
forecast = pd.DataFrame({
    "Month": ["Next Month (Forecast)"],
    "Value": [forecast_value]
})

trend_df = pd.concat([monthly[["Month", "Value"]], forecast])

fig_trend = px.line(
    trend_df,
    x="Month",
    y="Value",
    markers=True,
    template="plotly_white",
    labels={"Value": "Sales Value (₹)"}
)

fig_trend.add_scatter(
    x=monthly["Month"],
    y=monthly["Moving_Avg"],
    mode="lines",
    name="3M Moving Avg",
    line=dict(color="#1F7A8C", width=3, dash="dash")
)

st.plotly_chart(fig_trend, use_container_width=True)

if len(monthly) > 1:
    last_value = monthly.iloc[-1]["Value"]
    prev_value = monthly.iloc[-2]["Value"]
    mom_change = ((last_value - prev_value) / prev_value) * 100 if prev_value else 0
    st.markdown(
        f"<div class='section-note'>Latest month change: {mom_change:+.1f}% "
        f"with forecast at {format_money(forecast_value)}.</div>",
        unsafe_allow_html=True
    )

st.markdown("<hr>", unsafe_allow_html=True)

# =========================
# COMPARISON: VALUE VS QUANTITY
# =========================
st.subheader("Value vs Quantity Comparison")

comp_df = (
    filtered_df.groupby("Finished Products")
    .agg(Value=("Value", "sum"), Quantity=("Quantity", "sum"))
    .sort_values("Value", ascending=False)
    .head(top_n)
    .reset_index()
)

comp_long = comp_df.melt(
    id_vars="Finished Products",
    value_vars=["Value", "Quantity"],
    var_name="Metric",
    value_name="Amount"
)

fig_comp = px.bar(
    comp_long,
    x="Finished Products",
    y="Amount",
    color="Metric",
    barmode="group",
    template="plotly_white",
    color_discrete_sequence=["#1F7A8C", "#FFB703"],
    labels={"Amount": "Amount", "Finished Products": "Product"}
)

st.plotly_chart(fig_comp, use_container_width=True)

if not comp_df.empty:
    highest_value = comp_df.iloc[0]
    highest_qty = comp_df.sort_values("Quantity", ascending=False).iloc[0]
    st.markdown(
        f"<div class='section-note'>Highest value: <b>{highest_value['Finished Products']}</b> "
        f"at {format_money(highest_value['Value'])}. Highest quantity: "
        f"<b>{highest_qty['Finished Products']}</b> at {format_int(highest_qty['Quantity'])} packets.</div>",
        unsafe_allow_html=True
    )

st.markdown("<hr>", unsafe_allow_html=True)

# =========================
# MOMENTUM ANALYSIS
# =========================
st.subheader("Month-over-Month Momentum")

if len(monthly) > 1:
    momentum = monthly[["Month", "Value"]].copy()
    momentum["MoM_Change"] = momentum["Value"].pct_change() * 100

    fig_mom = px.bar(
        momentum,
        x="Month",
        y="MoM_Change",
        template="plotly_white",
        labels={"MoM_Change": "Change (%)"},
        color="MoM_Change",
        color_continuous_scale=px.colors.sequential.Tealgrn
    )
    st.plotly_chart(fig_mom, use_container_width=True)
    st.markdown(
        "<div class='section-note'>Positive bars show acceleration, negatives highlight slowdowns to investigate.</div>",
        unsafe_allow_html=True
    )
else:
    st.info("Add more months to enable momentum analysis.")

# =========================
# DATA TABLE
# =========================
with st.expander("📄 View Detailed Data"):
    st.dataframe(filtered_df)