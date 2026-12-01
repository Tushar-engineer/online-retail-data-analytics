"""
╔══════════════════════════════════════════════════════════════╗
║        Online Retail Analytics Dashboard  — dashbord.py     ║
║  Pages : Overview | Sales Trends | Geography | Products |   ║
║          Customer RFM | Category Analysis                   ║
║  Run   : streamlit run dashbord.py                          ║
╚══════════════════════════════════════════════════════════════╝
"""

# ── Standard library ──────────────────────────────────────────
import os
import warnings
warnings.filterwarnings("ignore")

# ── Third-party ───────────────────────────────────────────────
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import timedelta

# ══════════════════════════════════════════════════════════════
# 0. PAGE CONFIG  (must be the FIRST Streamlit call)
# ══════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="Online Retail Analytics",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════
# 1. CUSTOM CSS — dark-card theme with gradient header
# ══════════════════════════════════════════════════════════════
st.markdown("""
<style>
/* ── Global ── */
[data-testid="stAppViewContainer"] {
    background: #0f1117;
    color: #e0e0e0;
}
[data-testid="stSidebar"] {
    background: #161b2e;
}
h1, h2, h3, h4 { color: #ffffff; }

/* ── Metric cards ── */
.metric-card {
    background: linear-gradient(135deg, #1e2a45 0%, #232d47 100%);
    border-radius: 12px;
    padding: 20px 24px;
    border-left: 4px solid;
    margin-bottom: 10px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.3);
}
.metric-card.blue   { border-color: #4c9be8; }
.metric-card.green  { border-color: #3ecf8e; }
.metric-card.orange { border-color: #f6a623; }
.metric-card.purple { border-color: #a78bfa; }
.metric-card .label { font-size: 13px; color: #9aa0b4; text-transform: uppercase; letter-spacing: 1px; }
.metric-card .value { font-size: 28px; font-weight: 700; color: #ffffff; margin: 4px 0; }
.metric-card .delta { font-size: 13px; }
.delta-up   { color: #3ecf8e; }
.delta-down { color: #f56565; }

/* ── Section header banner ── */
.section-banner {
    background: linear-gradient(90deg, #1a1f3c, #2d3561);
    padding: 10px 20px;
    border-radius: 8px;
    margin: 18px 0 12px 0;
    border-left: 4px solid #4c9be8;
}
.section-banner h3 { margin: 0; color: #d1d5db; font-size: 18px; }

/* ── Insight box ── */
.insight-box {
    background: rgba(76,155,232,0.08);
    border: 1px solid rgba(76,155,232,0.25);
    border-radius: 10px;
    padding: 14px 18px;
    margin: 10px 0;
    font-size: 14px;
    color: #c9d1e0;
    line-height: 1.6;
}

/* ── Segment badge ── */
.seg-badge {
    display:inline-block; padding:3px 10px; border-radius:20px;
    font-size:12px; font-weight:600; margin:2px;
}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# 2. DATA LOADING  (cached so the Excel loads only once)
# ══════════════════════════════════════════════════════════════
@st.cache_data(show_spinner="⏳ Loading dataset…")
def load_data():
    """Read and clean the Online Retail dataset."""
    if os.path.exists("online_retail.csv.gz"):
        df = pd.read_csv("online_retail.csv.gz", low_memory=False)
    else:
        df = pd.read_excel("Online Retail.xlsx")

    # ── Cleaning pipeline ────────────────────────────────────
    df = df.drop_duplicates()                              # remove duplicate rows
    df = df.dropna(subset=["CustomerID", "Description"])   # keep rows with valid customer + product
    df["CustomerID"] = df["CustomerID"].astype(int)        # clean customer IDs (remove .0)
    df = df[~df["InvoiceNo"].astype(str).str.startswith("C")]  # drop cancellations (prefix 'C')
    df = df[df["Quantity"]  > 0]                           # keep positive quantities only
    df = df[df["UnitPrice"] > 0]                           # keep positive prices only
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]       # compute line-item revenue

    # ── Date features ────────────────────────────────────────
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["Year"]      = df["InvoiceDate"].dt.year
    df["Month"]     = df["InvoiceDate"].dt.month
    df["YearMonth"] = df["InvoiceDate"].dt.to_period("M").astype(str)
    df["Date"]      = df["InvoiceDate"].dt.date
    df["DayOfWeek"] = df["InvoiceDate"].dt.day_name()

    # ── Category tagging ────────────────────────────────────
    CATEGORIES = {
        "Home Decor"       : ["LIGHT", "MIRROR", "WALL", "CANDLE"],
        "Kitchenware"      : ["CAKESTAND", "CAKE", "PLATE", "CUP", "BOWL"],
        "Party Supplies"   : ["PARTY", "BUNTING", "BALLOON"],
        "Bags & Packaging" : ["BAG", "PACKAGING", "JUMBO"],
        "Craft Supplies"   : ["CRAFT", "PAPER", "SCISSORS"],
        "Stationery"       : ["PEN", "PENCIL", "NOTEBOOK"],
        "Toys & Games"     : ["TOY", "GAME", "PUZZLE"],
        "Garden & Outdoor" : ["GARDEN", "OUTDOOR", "PLANT"],
        "Textiles"         : ["CUSHION", "PILLOW", "BLANKET"],
        "Electronics"      : ["LED", "ELECTRIC"],
        "Accessories"      : ["PURSE", "WALLET", "KEYRING"],
        "Food & Beverage"  : ["TEA", "COFFEE", "FOOD"],
        "Books & Media"    : ["BOOK", "MANUAL", "MAGAZINE"],
        "Health & Beauty"  : ["SOAP", "SHAMPOO", "BEAUTY"],
        "Seasonal"         : ["CHRISTMAS", "XMAS", "HALLOWEEN"],
        "Postage"          : ["POSTAGE", "POST", "SHIPPING"],
    }

    def _categorize(desc):
        if pd.isna(desc):
            return "Other"
        d = str(desc).upper()
        for cat, kws in CATEGORIES.items():
            if any(k in d for k in kws):
                return cat
        return "Other"

    df["Category"] = df["Description"].apply(_categorize)
    return df


@st.cache_data(show_spinner=False)
def compute_rfm(df: pd.DataFrame):
    """Calculate RFM metrics and customer segments."""
    ref_date = df["InvoiceDate"].max() + timedelta(days=1)

    rfm = df.groupby("CustomerID").agg(
        Recency=("InvoiceDate", lambda x: (ref_date - x.max()).days),
        Frequency=("InvoiceNo", "nunique"),
        Monetary=("Revenue", "sum"),
    ).reset_index()

    # Score each metric into 5 quintile bands (1 = worst, 5 = best)
    rfm["R"] = pd.qcut(rfm["Recency"].rank(method="first"),  5, labels=[5,4,3,2,1]).astype(int)
    rfm["F"] = pd.qcut(rfm["Frequency"].rank(method="first"), 5, labels=[1,2,3,4,5]).astype(int)
    rfm["M"] = pd.qcut(rfm["Monetary"].rank(method="first"),  5, labels=[1,2,3,4,5]).astype(int)
    rfm["RFM_Sum"] = rfm["R"] + rfm["F"] + rfm["M"]

    def _segment(row):
        r, f, m = row["R"], row["F"], row["M"]
        if r >= 4 and f >= 4 and m >= 4:            return "Champions"
        if r <= 2 and f >= 4 and m >= 4:            return "Cannot Lose Them"
        if r >= 3 and f >= 4 and m >= 3:            return "Loyal Customers"
        if r >= 4 and f >= 2 and m >= 2:            return "Potential Loyalists"
        if r >= 4 and f <= 2 and m >= 2:            return "New Customers"
        if r >= 4 and f == 1 and m == 1:            return "Promising"
        if r == 3 and f >= 2 and m >= 2:            return "Need Attention"
        if r <= 2 and f >= 3 and m >= 3:            return "At Risk"
        if r == 2 and f <= 2 and m <= 2:            return "About to Sleep"
        if r == 1 and f <= 2 and m <= 2:            return "Hibernating"
        return "Lost"

    rfm["Segment"] = rfm.apply(_segment, axis=1)
    return rfm


# ══════════════════════════════════════════════════════════════
# 3. PLOTLY THEME — dark style consistent with page CSS
# ══════════════════════════════════════════════════════════════
PLOTLY_LAYOUT = dict(
    paper_bgcolor="#0f1117",
    plot_bgcolor="#161b2e",
    font=dict(color="#c9d1e0", size=12),
    title_font=dict(color="#ffffff", size=15),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#c9d1e0")),
    coloraxis_colorbar=dict(tickfont=dict(color="#c9d1e0")),
    xaxis=dict(gridcolor="#252d44", linecolor="#252d44", tickfont=dict(color="#9aa0b4")),
    yaxis=dict(gridcolor="#252d44", linecolor="#252d44", tickfont=dict(color="#9aa0b4")),
    margin=dict(t=50, b=40, l=50, r=20),
)

PALETTE      = px.colors.qualitative.Vivid
PALETTE_SEQ  = "Blues"
ACCENT_BLUE  = "#4c9be8"
ACCENT_GREEN = "#3ecf8e"
ACCENT_ORG   = "#f6a623"
ACCENT_PURP  = "#a78bfa"


def apply_theme(fig):
    """Apply the dark dashboard theme to any Plotly figure."""
    fig.update_layout(**PLOTLY_LAYOUT)
    return fig


# ══════════════════════════════════════════════════════════════
# 4. HELPER WIDGETS
# ══════════════════════════════════════════════════════════════
def metric_card(label, value, delta=None, color="blue"):
    delta_html = ""
    if delta is not None:
        cls = "delta-up" if "▲" in delta else "delta-down"
        delta_html = f'<div class="delta {cls}">{delta}</div>'
    st.markdown(f"""
    <div class="metric-card {color}">
        <div class="label">{label}</div>
        <div class="value">{value}</div>
        {delta_html}
    </div>""", unsafe_allow_html=True)


def section(title, icon="📊"):
    st.markdown(f"""
    <div class="section-banner"><h3>{icon} {title}</h3></div>
    """, unsafe_allow_html=True)


def insight(text):
    st.markdown(f'<div class="insight-box">💡 {text}</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# 5. SIDEBAR — navigation + filters
# ══════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🛒 Online Retail")
    st.markdown("**Analytics Dashboard**")
    st.divider()

    page = st.radio(
        "Navigation",
        ["🏠 Overview", "📈 Sales Trends", "🌍 Geography",
         "📦 Products", "👥 Customer RFM", "🏷️ Categories"],
        label_visibility="collapsed",
    )
    st.divider()

    # Country filter (applies to Overview, Sales, Geography pages)
    st.markdown("**🌐 Country Filter**")
    _country_placeholder = st.empty()   # filled after data loads

    st.divider()
    st.markdown("**📅 Date Range**")
    _date_placeholder_start = st.empty()
    _date_placeholder_end   = st.empty()

    st.divider()
    st.caption("Data: Online Retail.xlsx  |  Dec 2010 – Dec 2011")


# ══════════════════════════════════════════════════════════════
# 6. LOAD DATA
# ══════════════════════════════════════════════════════════════
df_full = load_data()
rfm     = compute_rfm(df_full)

# ── Sidebar filters (now that data is loaded) ────────────────
all_countries = sorted(df_full["Country"].unique())
sel_countries = _country_placeholder.multiselect(
    "Filter Countries", all_countries,
    default=all_countries[:10],
    label_visibility="collapsed",
)

min_date = df_full["Date"].min()
max_date = df_full["Date"].max()

sel_start = _date_placeholder_start.date_input("From", value=min_date, min_value=min_date, max_value=max_date)
sel_end   = _date_placeholder_end.date_input("To",   value=max_date, min_value=min_date, max_value=max_date)

# Apply filters
df = df_full.copy()
if sel_countries:
    df = df[df["Country"].isin(sel_countries)]
df = df[(df["Date"] >= sel_start) & (df["Date"] <= sel_end)]


# ══════════════════════════════════════════════════════════════
# PAGE 1 — OVERVIEW
# ══════════════════════════════════════════════════════════════
if page == "🏠 Overview":
    # ── Hero header ─────────────────────────────────────────
    st.markdown("""
    <div style="background:linear-gradient(135deg,#1a1f3c,#2d3561);
                padding:28px 32px; border-radius:14px; margin-bottom:24px;
                border:1px solid #2d3561;">
        <h1 style="margin:0; font-size:32px;">🛒 Online Retail Analytics</h1>
        <p style="color:#9aa0b4; margin:6px 0 0 0; font-size:15px;">
            Dec 2010 – Dec 2011 &nbsp;|&nbsp; UK-based E-commerce &nbsp;|&nbsp; 541K raw transactions
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ── KPI row ─────────────────────────────────────────────
    section("Key Performance Indicators", "📊")
    c1, c2, c3, c4 = st.columns(4)
    with c1: metric_card("Total Revenue", f"£{df['Revenue'].sum():,.0f}", color="blue")
    with c2: metric_card("Unique Customers", f"{df['CustomerID'].nunique():,}", color="green")
    with c3: metric_card("Total Orders", f"{df['InvoiceNo'].nunique():,}", color="orange")
    with c4: metric_card("Unique Products", f"{df['StockCode'].nunique():,}", color="purple")

    c1, c2, c3, c4 = st.columns(4)
    with c1: metric_card("Avg Order Value", f"£{df.groupby('InvoiceNo')['Revenue'].sum().mean():,.0f}", color="blue")
    with c2: metric_card("Countries", f"{df['Country'].nunique()}", color="green")
    with c3: metric_card("Avg Items/Order", f"{df.groupby('InvoiceNo')['Quantity'].sum().mean():,.1f}", color="orange")
    with c4: metric_card("Peak Month Revenue", f"£{df.groupby('YearMonth')['Revenue'].sum().max():,.0f}", color="purple")

    # ── Revenue trend mini-chart ─────────────────────────────
    section("Monthly Revenue Snapshot", "📆")
    monthly = df.groupby("YearMonth")["Revenue"].sum().reset_index()
    fig = px.bar(monthly, x="YearMonth", y="Revenue",
                 color_discrete_sequence=[ACCENT_BLUE])
    fig.update_traces(marker_line_width=0)
    fig.update_layout(xaxis_title="Month", yaxis_title="Revenue (£)", title="Monthly Revenue")
    apply_theme(fig)
    st.plotly_chart(fig, use_container_width=True)

    # ── Revenue by country donut ─────────────────────────────
    col1, col2 = st.columns([1, 1])
    with col1:
        section("Revenue Share by Country (Top 8)", "🌍")
        ctry = df.groupby("Country")["Revenue"].sum().nlargest(8).reset_index()
        fig2 = px.pie(ctry, names="Country", values="Revenue",
                      hole=0.55, color_discrete_sequence=PALETTE)
        fig2.update_traces(textinfo="percent+label", hovertemplate="%{label}: £%{value:,.0f}")
        apply_theme(fig2)
        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        section("Top 10 Products by Revenue", "📦")
        prods = df.groupby("Description")["Revenue"].sum().nlargest(10).reset_index()
        prods["Desc_short"] = prods["Description"].str[:40]
        fig3 = px.bar(prods[::-1], x="Revenue", y="Desc_short", orientation="h",
                      color="Revenue", color_continuous_scale=PALETTE_SEQ)
        fig3.update_layout(yaxis_title="", xaxis_title="Revenue (£)", coloraxis_showscale=False)
        apply_theme(fig3)
        st.plotly_chart(fig3, use_container_width=True)

    insight("November 2011 was the peak month (£1.16M). UK dominates with ~82% of revenue. The dataset contains 1 year of transactional data from a UK-based gift retailer.")


# ══════════════════════════════════════════════════════════════
# PAGE 2 — SALES TRENDS
# ══════════════════════════════════════════════════════════════
elif page == "📈 Sales Trends":
    st.title("📈 Sales & Revenue Trends")

    # Monthly stats
    monthly = df.groupby("YearMonth").agg(
        Revenue=("Revenue", "sum"),
        Quantity=("Quantity", "sum"),
        Orders=("InvoiceNo", "nunique"),
        Customers=("CustomerID", "nunique"),
    ).reset_index()

    section("Monthly Revenue & Orders", "💰")
    # Dual-axis chart: Revenue bars + Orders line
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=monthly["YearMonth"], y=monthly["Revenue"],
                         name="Revenue (£)", marker_color=ACCENT_BLUE, opacity=0.85),
                  secondary_y=False)
    fig.add_trace(go.Scatter(x=monthly["YearMonth"], y=monthly["Orders"],
                             name="Orders", line=dict(color=ACCENT_ORG, width=2.5),
                             mode="lines+markers"),
                  secondary_y=True)
    fig.update_yaxes(title_text="Revenue (£)", secondary_y=False, gridcolor="#252d44")
    fig.update_yaxes(title_text="Number of Orders", secondary_y=True, gridcolor="rgba(0,0,0,0)")
    fig.update_layout(title="Monthly Revenue (bars) vs Orders (line)")
    apply_theme(fig)
    st.plotly_chart(fig, use_container_width=True)

    # Monthly Quantity & Customers side by side
    c1, c2 = st.columns(2)
    with c1:
        section("Monthly Quantity Sold", "📦")
        fig_q = px.area(monthly, x="YearMonth", y="Quantity",
                        color_discrete_sequence=[ACCENT_GREEN])
        fig_q.update_layout(xaxis_title="Month", yaxis_title="Units Sold")
        apply_theme(fig_q)
        st.plotly_chart(fig_q, use_container_width=True)
    with c2:
        section("Monthly Unique Customers", "👤")
        fig_c = px.area(monthly, x="YearMonth", y="Customers",
                        color_discrete_sequence=[ACCENT_PURP])
        fig_c.update_layout(xaxis_title="Month", yaxis_title="Unique Customers")
        apply_theme(fig_c)
        st.plotly_chart(fig_c, use_container_width=True)

    section("Average Order Value (AOV) Over Time", "💳")
    order_vals = df.groupby("InvoiceNo").agg(
        Order_Value=("Revenue", "sum"),
        YearMonth=("YearMonth", "first"),
    ).reset_index()
    aov_monthly = order_vals.groupby("YearMonth").agg(
        Avg_AOV=("Order_Value", "mean"),
        Median_AOV=("Order_Value", "median"),
    ).reset_index()
    fig_aov = go.Figure()
    fig_aov.add_trace(go.Scatter(x=aov_monthly["YearMonth"], y=aov_monthly["Avg_AOV"],
                                 mode="lines+markers", name="Mean AOV",
                                 line=dict(color=ACCENT_BLUE, width=2.5)))
    fig_aov.add_trace(go.Scatter(x=aov_monthly["YearMonth"], y=aov_monthly["Median_AOV"],
                                 mode="lines+markers", name="Median AOV",
                                 line=dict(color=ACCENT_GREEN, width=2.5, dash="dash")))
    fig_aov.update_layout(title="Mean vs Median AOV by Month",
                          xaxis_title="Month", yaxis_title="Order Value (£)")
    apply_theme(fig_aov)
    st.plotly_chart(fig_aov, use_container_width=True)

    section("Day-of-Week Revenue Heatmap", "🗓️")
    df["Hour"] = df["InvoiceDate"].dt.hour
    dow_hour = df.groupby(["DayOfWeek", "Hour"])["Revenue"].sum().reset_index()
    dow_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    dow_hour["DayOfWeek"] = pd.Categorical(dow_hour["DayOfWeek"], categories=dow_order, ordered=True)
    dow_pivot = dow_hour.pivot(index="DayOfWeek", columns="Hour", values="Revenue").fillna(0)
    fig_hw = px.imshow(dow_pivot, color_continuous_scale="Blues",
                       labels=dict(x="Hour of Day", y="Day of Week", color="Revenue (£)"),
                       title="Revenue Heatmap: Day × Hour")
    apply_theme(fig_hw)
    fig_hw.update_layout(coloraxis_colorbar=dict(tickfont=dict(color="#c9d1e0")))
    st.plotly_chart(fig_hw, use_container_width=True)

    insight("Sales spike in September–November 2011 (holiday pre-season). The highest single-day revenue was £184K. Most orders are placed on weekday mornings (10–12 AM).")


# ══════════════════════════════════════════════════════════════
# PAGE 3 — GEOGRAPHY
# ══════════════════════════════════════════════════════════════
elif page == "🌍 Geography":
    st.title("🌍 Geographic Distribution")

    country_stats = df.groupby("Country").agg(
        Revenue=("Revenue", "sum"),
        Quantity=("Quantity", "sum"),
        Orders=("InvoiceNo", "nunique"),
        Customers=("CustomerID", "nunique"),
    ).reset_index()
    country_stats["AOV"]              = country_stats["Revenue"] / country_stats["Orders"]
    country_stats["Revenue_Per_Cust"] = country_stats["Revenue"] / country_stats["Customers"]

    top_n = st.slider("Top N countries to show", 5, 30, 10)
    top_c = country_stats.nlargest(top_n, "Revenue")

    section(f"Top {top_n} Countries — Revenue Deep-Dive", "💰")
    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(top_c[::-1], x="Revenue", y="Country", orientation="h",
                     color="Revenue", color_continuous_scale="Blues",
                     title="Total Revenue (£)")
        apply_theme(fig)
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig2 = px.bar(top_c[::-1], x="AOV", y="Country", orientation="h",
                      color="AOV", color_continuous_scale="Greens",
                      title="Average Order Value (£)")
        apply_theme(fig2)
        fig2.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig2, use_container_width=True)

    section("Revenue per Customer vs Total Revenue (Bubble)", "🫧")
    fig_b = px.scatter(
        country_stats.query("Revenue > 1000"),
        x="Customers", y="Revenue_Per_Cust",
        size="Revenue", color="Country",
        hover_name="Country",
        hover_data={"Revenue": ":,.0f", "AOV": ":,.0f"},
        title="Bubble size = Total Revenue  |  Axes = Customers vs Revenue-per-Customer",
        color_discrete_sequence=PALETTE,
        size_max=60,
    )
    apply_theme(fig_b)
    st.plotly_chart(fig_b, use_container_width=True)

    section("Revenue Breakdown — Treemap", "🗺️")
    fig_t = px.treemap(country_stats, path=["Country"], values="Revenue",
                       color="AOV", color_continuous_scale="RdBu",
                       title="Country Treemap (size=Revenue, colour=AOV)")
    apply_theme(fig_t)
    st.plotly_chart(fig_t, use_container_width=True)

    insight(f"UK drives {country_stats[country_stats.Country=='United Kingdom']['Revenue'].sum()/country_stats['Revenue'].sum()*100:.0f}% of revenue. Netherlands and Singapore have the highest AOV, suggesting wholesale buyers. Consider targeted campaigns for mid-tier countries like Germany and France.")


# ══════════════════════════════════════════════════════════════
# PAGE 4 — PRODUCTS
# ══════════════════════════════════════════════════════════════
elif page == "📦 Products":
    st.title("📦 Top Performing Products")

    prod = df.groupby(["StockCode", "Description"]).agg(
        Revenue=("Revenue", "sum"),
        Quantity=("Quantity", "sum"),
        Orders=("InvoiceNo", "nunique"),
        Avg_Price=("UnitPrice", "mean"),
    ).reset_index()
    prod["Desc_short"] = prod["Description"].str[:45]

    top_n_prod = st.slider("Top N products", 10, 50, 20)

    section(f"Top {top_n_prod} by Revenue", "💰")
    top_rev = prod.nlargest(top_n_prod, "Revenue")
    fig = px.bar(top_rev[::-1], x="Revenue", y="Desc_short", orientation="h",
                 color="Revenue", color_continuous_scale="Blues",
                 hover_data={"Quantity": True, "Orders": True})
    apply_theme(fig)
    fig.update_layout(yaxis_title="", coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        section(f"Top {top_n_prod} by Quantity Sold", "📦")
        top_qty = prod.nlargest(top_n_prod, "Quantity")
        fig2 = px.bar(top_qty[::-1], x="Quantity", y="Desc_short", orientation="h",
                      color="Quantity", color_continuous_scale="Greens")
        apply_theme(fig2)
        fig2.update_layout(yaxis_title="", coloraxis_showscale=False)
        st.plotly_chart(fig2, use_container_width=True)

    with c2:
        section("Revenue vs Quantity — Scatter", "📊")
        fig3 = px.scatter(prod.query("Revenue > 1000"), x="Quantity", y="Revenue",
                          size="Orders", color="Avg_Price",
                          hover_name="Description",
                          color_continuous_scale="Viridis",
                          title="Revenue vs Qty (bubble=Orders, colour=AvgPrice)")
        apply_theme(fig3)
        st.plotly_chart(fig3, use_container_width=True)

    section("Product Price Distribution", "💷")
    fig_hist = px.histogram(prod.query("Avg_Price < 50"), x="Avg_Price", nbins=60,
                            color_discrete_sequence=[ACCENT_PURP],
                            title="Distribution of Average Unit Prices (< £50)")
    apply_theme(fig_hist)
    fig_hist.update_layout(xaxis_title="Average Unit Price (£)", yaxis_title="Number of Products")
    st.plotly_chart(fig_hist, use_container_width=True)

    insight("REGENCY CAKESTAND 3 TIER is the #1 revenue product (£142K). PAPER CRAFT, LITTLE BIRDIE dominates quantity with 80,995 units — driven by a single bulk order. Cross-selling high-volume low-price items with premium products can lift AOV.")


# ══════════════════════════════════════════════════════════════
# PAGE 5 — CUSTOMER RFM
# ══════════════════════════════════════════════════════════════
elif page == "👥 Customer RFM":
    st.title("👥 Customer RFM Analysis")

    # Segment colour map
    SEG_COLOURS = {
        "Champions"         : "#3ecf8e",
        "Loyal Customers"   : "#4c9be8",
        "Potential Loyalists": "#a78bfa",
        "New Customers"     : "#f6a623",
        "Promising"         : "#fbbf24",
        "Need Attention"    : "#fb923c",
        "About to Sleep"    : "#f87171",
        "At Risk"           : "#ef4444",
        "Cannot Lose Them"  : "#dc2626",
        "Hibernating"       : "#6b7280",
        "Lost"              : "#374151",
    }

    seg_stats = rfm.groupby("Segment").agg(
        Customers=("CustomerID", "count"),
        Avg_Recency=("Recency", "mean"),
        Avg_Frequency=("Frequency", "mean"),
        Avg_Monetary=("Monetary", "mean"),
        Total_Revenue=("Monetary", "sum"),
    ).reset_index()
    seg_stats["Revenue_Pct"] = seg_stats["Total_Revenue"] / seg_stats["Total_Revenue"].sum() * 100

    # ── KPIs ────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    champs = seg_stats[seg_stats.Segment=="Champions"]
    atrisk = seg_stats[seg_stats.Segment=="At Risk"]
    with c1: metric_card("Customers Analysed", f"{len(rfm):,}", color="blue")
    with c2: metric_card("Champions", f"{int(champs['Customers'].values[0]) if len(champs) else 0:,}", color="green")
    with c3: metric_card("At Risk", f"{int(atrisk['Customers'].values[0]) if len(atrisk) else 0:,}", color="orange")
    with c4: metric_card("Segments", f"{rfm['Segment'].nunique()}", color="purple")

    section("Segment Distribution", "🥧")
    c1, c2 = st.columns(2)
    with c1:
        fig_pie = px.pie(seg_stats, names="Segment", values="Customers",
                         hole=0.5, color="Segment",
                         color_discrete_map=SEG_COLOURS,
                         title="Customer Count by Segment")
        apply_theme(fig_pie)
        st.plotly_chart(fig_pie, use_container_width=True)
    with c2:
        fig_rev = px.pie(seg_stats, names="Segment", values="Total_Revenue",
                         hole=0.5, color="Segment",
                         color_discrete_map=SEG_COLOURS,
                         title="Revenue Contribution by Segment")
        apply_theme(fig_rev)
        st.plotly_chart(fig_rev, use_container_width=True)

    section("Segment Comparison — Avg RFM Values", "📊")
    seg_melt = seg_stats.melt(id_vars="Segment",
                               value_vars=["Avg_Recency","Avg_Frequency","Avg_Monetary"],
                               var_name="Metric", value_name="Value")
    fig_grp = px.bar(seg_melt, x="Segment", y="Value", color="Metric",
                     barmode="group", color_discrete_sequence=[ACCENT_ORG, ACCENT_BLUE, ACCENT_GREEN])
    apply_theme(fig_grp)
    fig_grp.update_layout(xaxis_tickangle=-40)
    st.plotly_chart(fig_grp, use_container_width=True)

    section("RFM 3D Scatter (R, F, M)", "🔮")
    rfm_samp = rfm.sample(min(2000, len(rfm)), random_state=42)
    fig3d = px.scatter_3d(rfm_samp, x="Recency", y="Frequency", z="Monetary",
                           color="Segment", hover_data=["CustomerID","RFM_Sum"],
                           color_discrete_map=SEG_COLOURS, opacity=0.7,
                           title="3-D RFM Distribution")
    fig3d.update_layout(paper_bgcolor="#0f1117", plot_bgcolor="#0f1117",
                        font_color="#c9d1e0")
    st.plotly_chart(fig3d, use_container_width=True)

    section("RFM Heatmap — Avg Monetary Value (R × F)", "🌡️")
    pivot = rfm.pivot_table(values="Monetary", index="R", columns="F", aggfunc="mean")
    pivot.index = [f"R={i}" for i in pivot.index]
    pivot.columns = [f"F={i}" for i in pivot.columns]
    fig_hm = px.imshow(pivot, color_continuous_scale="YlOrRd", text_auto=".0f",
                       title="Average Monetary Value by Recency × Frequency Scores")
    apply_theme(fig_hm)
    st.plotly_chart(fig_hm, use_container_width=True)

    section("Segment Detail Table", "📋")
    st.dataframe(
        seg_stats.sort_values("Total_Revenue", ascending=False)
        .rename(columns={
            "Avg_Recency":"Avg Recency (days)",
            "Avg_Frequency":"Avg Frequency",
            "Avg_Monetary":"Avg Monetary (£)",
            "Total_Revenue":"Total Revenue (£)",
            "Revenue_Pct":"Revenue %",
        })
        .style.format({
            "Avg Recency (days)": "{:.0f}",
            "Avg Frequency": "{:.1f}",
            "Avg Monetary (£)": "£{:,.0f}",
            "Total Revenue (£)": "£{:,.0f}",
            "Revenue %": "{:.1f}%",
        })
        .background_gradient(cmap="Blues", subset=["Total Revenue (£)"]),
        use_container_width=True,
    )

    insight("Champions and Loyal Customers together drive the majority of revenue. 'Cannot Lose Them' segment needs urgent win-back campaigns. Use personalised email sequences for 'At Risk' customers before they churn permanently.")


# ══════════════════════════════════════════════════════════════
# PAGE 6 — CATEGORIES
# ══════════════════════════════════════════════════════════════
elif page == "🏷️ Categories":
    st.title("🏷️ Product Category Analysis")

    cat_stats = df.groupby("Category").agg(
        Revenue=("Revenue", "sum"),
        Quantity=("Quantity", "sum"),
        Orders=("InvoiceNo", "nunique"),
        Transactions=("Revenue", "count"),
        Avg_Value=("Revenue", "mean"),
        Unique_Products=("StockCode", "nunique"),
    ).reset_index()
    cat_stats["Revenue_Pct"] = cat_stats["Revenue"] / cat_stats["Revenue"].sum() * 100
    cat_stats = cat_stats.sort_values("Revenue", ascending=False).reset_index(drop=True)

    section("Revenue by Category", "💰")
    fig = px.bar(cat_stats[::-1], x="Revenue", y="Category", orientation="h",
                 color="Revenue", color_continuous_scale="Blues",
                 text=cat_stats[::-1]["Revenue_Pct"].map("{:.1f}%".format))
    apply_theme(fig)
    fig.update_traces(textposition="outside", textfont_color="#c9d1e0")
    fig.update_layout(coloraxis_showscale=False, yaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        section("Revenue Distribution — Sunburst", "☀️")
        fig_sb = px.sunburst(cat_stats.head(12), path=["Category"], values="Revenue",
                             color="Avg_Value", color_continuous_scale="RdBu",
                             title="Revenue Sunburst (colour=Avg Transaction Value)")
        apply_theme(fig_sb)
        st.plotly_chart(fig_sb, use_container_width=True)
    with c2:
        section("Unique Products per Category", "🔢")
        fig_p = px.bar(cat_stats[::-1], x="Unique_Products", y="Category", orientation="h",
                       color="Unique_Products", color_continuous_scale="Purp")
        apply_theme(fig_p)
        fig_p.update_layout(coloraxis_showscale=False, yaxis_title="")
        st.plotly_chart(fig_p, use_container_width=True)

    section("Average Transaction Value vs Total Revenue (Quadrant)", "🎯")
    median_avg = cat_stats["Avg_Value"].median()
    median_rev = cat_stats["Revenue"].median()
    fig_q = px.scatter(cat_stats, x="Avg_Value", y="Revenue",
                       size="Transactions", color="Category",
                       hover_name="Category",
                       hover_data={"Revenue": ":,.0f", "Avg_Value": ":.2f"},
                       title="Category Quadrant: Avg Value × Total Revenue",
                       color_discrete_sequence=PALETTE, size_max=50)
    fig_q.add_hline(y=median_rev, line_dash="dash", line_color="#9aa0b4", opacity=0.5)
    fig_q.add_vline(x=median_avg, line_dash="dash", line_color="#9aa0b4", opacity=0.5)
    # Quadrant labels
    for txt, x_, y_ in [("★ High Value\nHigh Revenue", cat_stats["Avg_Value"].max()*0.75, cat_stats["Revenue"].max()*0.85),
                         ("Low Value\nHigh Revenue",   cat_stats["Avg_Value"].min()*1.1, cat_stats["Revenue"].max()*0.85)]:
        fig_q.add_annotation(x=x_, y=y_, text=txt, showarrow=False,
                              font=dict(color="#9aa0b4", size=10))
    apply_theme(fig_q)
    st.plotly_chart(fig_q, use_container_width=True)

    section("Monthly Revenue by Category (Stacked Area)", "📅")
    cat_monthly = df.groupby(["YearMonth","Category"])["Revenue"].sum().reset_index()
    top_cats = cat_stats.head(8)["Category"].tolist()
    cat_monthly_top = cat_monthly[cat_monthly["Category"].isin(top_cats)]
    fig_area = px.area(cat_monthly_top, x="YearMonth", y="Revenue", color="Category",
                       color_discrete_sequence=PALETTE,
                       title="Monthly Revenue by Top 8 Categories")
    apply_theme(fig_area)
    st.plotly_chart(fig_area, use_container_width=True)

    section("Detailed Category Table", "📋")
    st.dataframe(
        cat_stats.style.format({
            "Revenue": "£{:,.0f}", "Revenue_Pct": "{:.1f}%",
            "Avg_Value": "£{:.2f}", "Quantity": "{:,.0f}",
        }).background_gradient(cmap="Blues", subset=["Revenue"]),
        use_container_width=True,
    )

    insight("'Other' category is the revenue leader (51%) because many products lack exact keyword matches — consider refining categorisation. Kitchenware and Bags are strong performers with well-defined keywords. Craft Supplies has the highest average transaction value among named categories.")
