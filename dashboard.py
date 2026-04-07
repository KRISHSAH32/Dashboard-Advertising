"""
=============================================================================
 Advertising Budget Allocation & Performance Analysis
 Interactive Multi-Page Streamlit Dashboard
=============================================================================
 Run:  streamlit run dashboard.py --server.headless true
=============================================================================
"""

import os
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Ad Budget Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS for modern dark-themed card design ────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="st-"] { font-family: 'Inter', sans-serif; }

.main > div { padding-top: 1rem; }

div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    border: 1px solid #475569;
    border-radius: 12px;
    padding: 16px 20px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}
div[data-testid="stMetric"] label { color: #94a3b8 !important; font-size: 0.82rem !important; }
div[data-testid="stMetric"] div[data-testid="stMetricValue"] { color: #f1f5f9 !important; font-weight: 700 !important; }

div[data-testid="stTabs"] button {
    font-weight: 600; font-size: 0.95rem;
    border-radius: 8px 8px 0 0;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
    background: #1e293b; color: #38bdf8;
    border-bottom: 3px solid #38bdf8;
}

.insight-box {
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    border-left: 4px solid #38bdf8;
    border-radius: 8px;
    padding: 14px 18px;
    margin: 8px 0;
    color: #e2e8f0;
}
.insight-box strong { color: #38bdf8; }

.section-header {
    background: linear-gradient(90deg, #0f172a 0%, transparent 100%);
    padding: 8px 16px;
    border-radius: 8px;
    margin-bottom: 12px;
    border-left: 4px solid #f59e0b;
}
</style>
""", unsafe_allow_html=True)

# ── Data Loading ─────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROCESSED_CSV = os.path.join(BASE_DIR, "processed_advertising_data.csv")
RAW_CSV = os.path.join(BASE_DIR, "Advertising Budget Allocation Dataset.csv")


@st.cache_data
def load_data():
    df = pd.read_csv(PROCESSED_CSV)
    return df


@st.cache_data
def load_raw_data():
    if os.path.exists(RAW_CSV):
        return pd.read_csv(RAW_CSV)
    return None


if not os.path.exists(PROCESSED_CSV):
    st.error(
        f"Processed CSV not found at `{PROCESSED_CSV}`.\n\n"
        "Run `python pyspark_pipeline.py` first."
    )
    st.stop()

df = load_data()
raw_df = load_raw_data()

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎛️ Control Panel")
    st.markdown("---")

    st.markdown("**Data Filters**")
    sel_regions = st.multiselect(
        "Region",
        sorted(df["Region"].dropna().unique()),
        default=sorted(df["Region"].dropna().unique()),
    )
    sel_categories = st.multiselect(
        "Shopping Category",
        sorted(df["Shopping_Category"].dropna().unique()),
        default=sorted(df["Shopping_Category"].dropna().unique()),
    )
    sel_budget = st.multiselect(
        "Budget Allocation",
        sorted(df["Ad_Budget_Allocation"].dropna().unique()),
        default=sorted(df["Ad_Budget_Allocation"].dropna().unique()),
    )
    sel_loyalty = st.multiselect(
        "Loyalty Status",
        sorted(df["Loyalty_Status"].dropna().unique()),
        default=sorted(df["Loyalty_Status"].dropna().unique()),
    )
    sel_season = st.multiselect(
        "Seasonality",
        sorted(df["Seasonality"].dropna().unique()),
        default=sorted(df["Seasonality"].dropna().unique()),
    )
    sel_gender = st.multiselect(
        "Gender",
        sorted(df["Gender"].dropna().unique()),
        default=sorted(df["Gender"].dropna().unique()),
    )

    st.markdown("---")
    roas_range = st.slider(
        "ROAS Range",
        float(df["ROAS"].min()),
        float(df["ROAS"].max()),
        (float(df["ROAS"].min()), float(df["ROAS"].max())),
        step=0.1,
    )
    clv_range = st.slider(
        "CLV Range ($)",
        float(df["CLV"].min()),
        float(df["CLV"].max()),
        (float(df["CLV"].min()), float(df["CLV"].max())),
        step=100.0,
    )

mask = (
    df["Region"].isin(sel_regions)
    & df["Shopping_Category"].isin(sel_categories)
    & df["Ad_Budget_Allocation"].isin(sel_budget)
    & df["Loyalty_Status"].isin(sel_loyalty)
    & df["Seasonality"].isin(sel_season)
    & df["Gender"].isin(sel_gender)
    & df["ROAS"].between(*roas_range)
    & df["CLV"].between(*clv_range)
)
filt = df[mask].copy()

# ── Title ────────────────────────────────────────────────────────────────────
st.markdown(
    "<h1 style='text-align:center; margin-bottom:0;'>"
    "📈 Advertising Budget Allocation & Performance Dashboard</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='text-align:center; color:#94a3b8; margin-top:0;'>"
    "End-to-end analytics pipeline &mdash; PySpark processed &bull; Streamlit visualized &bull; 246K+ records</p>",
    unsafe_allow_html=True,
)

if filt.empty:
    st.warning("No data matches current filters. Adjust the sidebar.")
    st.stop()

# ── KPI Row ──────────────────────────────────────────────────────────────────
k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Total Revenue", f"${filt['Total_Revenue'].sum():,.0f}")
k2.metric("Avg ROAS", f"{filt['ROAS'].mean():.2f}x")
k3.metric("Avg CLV", f"${filt['CLV'].mean():,.0f}")
k4.metric("Conversion Rate", f"{filt['Conversion_Rate'].mean()*100:.1f}%")
k5.metric("Avg CAC", f"${filt['CAC'].mean():,.0f}")
k6.metric("Customers", f"{len(filt):,}")

st.markdown("")

# ── Tabs ─────────────────────────────────────────────────────────────────────
tabs = st.tabs([
    "🔍 Data Overview",
    "🌍 Regional Analysis",
    "🛍️ Category & Budget",
    "👥 Customer Segments",
    "📊 Churn & Engagement",
    "💡 Business Insights",
])

COLOR_REGION = px.colors.qualitative.Vivid
COLOR_CAT = px.colors.qualitative.Pastel
COLOR_BUDGET = ["#38bdf8", "#f59e0b", "#ef4444"]
CHART_BG = "rgba(0,0,0,0)"
PLOT_TEMPLATE = "plotly_dark"


def styled_layout(fig, h=420):
    fig.update_layout(
        template=PLOT_TEMPLATE,
        height=h,
        paper_bgcolor=CHART_BG,
        plot_bgcolor=CHART_BG,
        margin=dict(l=40, r=40, t=50, b=40),
        font=dict(family="Inter"),
    )
    return fig


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 0 — Data Overview (reflects pipeline stages 1-3)
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[0]:
    st.markdown('<div class="section-header"><h3>Pipeline Stage 1-3: Data Loading, Cleaning & Feature Engineering</h3></div>', unsafe_allow_html=True)

    o1, o2, o3 = st.columns(3)
    raw_count = len(raw_df) if raw_df is not None else 246571
    o1.metric("Raw Records", f"{raw_count:,}")
    o2.metric("After Cleaning", f"{len(df):,}")
    o3.metric("Duplicates Removed", f"{raw_count - len(df):,}")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Column Schema (20 original + 7 engineered)**")
        schema_df = pd.DataFrame({
            "Column": df.columns,
            "Type": [str(df[c].dtype) for c in df.columns],
            "Non-Null": [df[c].notna().sum() for c in df.columns],
            "Unique": [df[c].nunique() for c in df.columns],
        })
        st.dataframe(schema_df, use_container_width=True, height=400)

    with c2:
        st.markdown("**Numeric Distributions (box plots)**")
        num_cols = ["CLV", "Total_Revenue", "ROAS", "CAC", "AOV", "Engagement_Score"]
        box_data = filt[num_cols].melt(var_name="Metric", value_name="Value")
        fig_box = px.box(box_data, x="Metric", y="Value", color="Metric",
                         color_discrete_sequence=px.colors.qualitative.Safe)
        styled_layout(fig_box, 400)
        fig_box.update_layout(showlegend=False, xaxis_title="")
        st.plotly_chart(fig_box, use_container_width=True)

    st.markdown("**Sample Data (first 10 rows)**")
    st.dataframe(filt.head(10), use_container_width=True)

    with st.expander("Feature Engineering Details"):
        st.markdown("""
| Feature | Formula | Purpose |
|---------|---------|---------|
| **Cost Per Conversion** | CAC / Conversion Rate | How much it costs to convert a customer |
| **Revenue CLV Ratio** | Revenue / CLV | How much of the lifetime value is already realized |
| **Net Profit Proxy** | Revenue - (CAC x Purchase Freq) | Approximate profit per customer |
| **Customer Value Score** | CLV x Conv Rate x (1 - Churn Prob) | Composite score ranking customers |
| **Engagement Tier** | High (>66) / Med (33-66) / Low (<33) | Behavioral segmentation |
| **Churn Risk** | High (>0.7) / Med (0.3-0.7) / Low (<0.3) | Retention priority flag |
| **Recency Tier** | Active/Warm/Cooling/Dormant | Recency-based segmentation |
        """)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — Regional Analysis
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[1]:
    st.markdown('<div class="section-header"><h3>Regional Performance Analysis</h3></div>', unsafe_allow_html=True)

    reg = filt.groupby("Region").agg(
        Total_Revenue=("Total_Revenue", "sum"),
        Avg_ROAS=("ROAS", "mean"),
        Avg_CLV=("CLV", "mean"),
        Avg_CAC=("CAC", "mean"),
        Customers=("ROAS", "count"),
        Avg_Conv_Rate=("Conversion_Rate", "mean"),
    ).reset_index()

    r1, r2 = st.columns(2)
    with r1:
        fig = px.bar(reg.sort_values("Total_Revenue", ascending=True),
                     x="Total_Revenue", y="Region", orientation="h",
                     color="Avg_ROAS", color_continuous_scale="Viridis",
                     text_auto=",.0f", title="Total Revenue by Region")
        styled_layout(fig, 380)
        fig.update_layout(coloraxis_colorbar_title="ROAS")
        st.plotly_chart(fig, use_container_width=True)

    with r2:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=reg["Region"], y=reg["Avg_CLV"], name="Avg CLV",
                             marker_color="#38bdf8", text=[f"${v:,.0f}" for v in reg["Avg_CLV"]],
                             textposition="outside"))
        fig.add_trace(go.Bar(x=reg["Region"], y=reg["Avg_CAC"], name="Avg CAC",
                             marker_color="#f59e0b", text=[f"${v:,.0f}" for v in reg["Avg_CAC"]],
                             textposition="outside"))
        fig.update_layout(title="CLV vs CAC by Region", barmode="group")
        styled_layout(fig, 380)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("**Region x Category Heatmap (Avg ROAS)**")
    heat = filt.groupby(["Region", "Shopping_Category"])["ROAS"].mean().reset_index()
    heat_pivot = heat.pivot(index="Region", columns="Shopping_Category", values="ROAS").fillna(0)
    fig_hm = px.imshow(heat_pivot.values, x=heat_pivot.columns.tolist(),
                       y=heat_pivot.index.tolist(), color_continuous_scale="YlOrRd",
                       aspect="auto", text_auto=".2f",
                       labels=dict(color="Avg ROAS"))
    styled_layout(fig_hm, 360)
    fig_hm.update_layout(xaxis_title="", yaxis_title="")
    st.plotly_chart(fig_hm, use_container_width=True)

    st.markdown(
        '<div class="insight-box"><strong>Insight:</strong> '
        'West region consistently leads in ROAS. Central region has the lowest efficiency — '
        'consider reducing budget or restructuring campaigns there.</div>',
        unsafe_allow_html=True,
    )


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — Category & Budget
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[2]:
    st.markdown('<div class="section-header"><h3>Shopping Category & Budget Allocation Analysis</h3></div>', unsafe_allow_html=True)

    b1, b2 = st.columns(2)
    with b1:
        cat = filt.groupby("Shopping_Category").agg(
            Total_Revenue=("Total_Revenue", "sum"),
            Avg_ROAS=("ROAS", "mean"),
            Avg_AOV=("AOV", "mean"),
        ).reset_index().sort_values("Avg_ROAS", ascending=False)

        fig = px.bar(cat, x="Shopping_Category", y="Avg_ROAS", color="Total_Revenue",
                     color_continuous_scale="Tealgrn", text_auto=".2f",
                     title="ROAS by Shopping Category")
        styled_layout(fig, 400)
        st.plotly_chart(fig, use_container_width=True)

    with b2:
        bdg = filt.groupby("Ad_Budget_Allocation")["Total_Revenue"].sum().reset_index()
        fig = px.pie(bdg, values="Total_Revenue", names="Ad_Budget_Allocation",
                     hole=0.5, color_discrete_sequence=COLOR_BUDGET,
                     title="Revenue Share by Budget Tier")
        fig.update_traces(textinfo="percent+label+value", texttemplate="%{label}<br>%{percent}<br>$%{value:,.0f}")
        styled_layout(fig, 400)
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    b3, b4 = st.columns(2)
    with b3:
        bdg_detail = filt.groupby("Ad_Budget_Allocation").agg(
            Avg_ROAS=("ROAS", "mean"),
            Avg_CLV=("CLV", "mean"),
            Avg_CAC=("CAC", "mean"),
            Avg_Conv=("Conversion_Rate", "mean"),
            Count=("ROAS", "count"),
        ).reset_index()
        fig = go.Figure()
        for col, color, name in [("Avg_ROAS", "#38bdf8", "Avg ROAS"),
                                  ("Avg_Conv", "#a78bfa", "Avg Conv Rate")]:
            fig.add_trace(go.Bar(x=bdg_detail["Ad_Budget_Allocation"],
                                 y=bdg_detail[col], name=name,
                                 marker_color=color, text=[f"{v:.2f}" for v in bdg_detail[col]],
                                 textposition="outside"))
        fig.update_layout(title="ROAS & Conversion by Budget Tier", barmode="group")
        styled_layout(fig, 380)
        st.plotly_chart(fig, use_container_width=True)

    with b4:
        fig = px.histogram(filt, x="Conversion_Rate", nbins=60,
                           color="Ad_Budget_Allocation", barmode="overlay",
                           opacity=0.55, color_discrete_sequence=COLOR_BUDGET,
                           title="Conversion Rate Distribution by Budget")
        styled_layout(fig, 380)
        fig.update_layout(legend=dict(orientation="h", y=1.12))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown(
        '<div class="insight-box"><strong>Insight:</strong> '
        '"High" budget tier generates &gt;99% of revenue. '
        'Conversion rate distributions are nearly identical across tiers, meaning '
        'higher budgets improve revenue through volume, not per-customer efficiency.</div>',
        unsafe_allow_html=True,
    )


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — Customer Segments
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[3]:
    st.markdown('<div class="section-header"><h3>Customer Segmentation Analysis</h3></div>', unsafe_allow_html=True)

    s1, s2 = st.columns(2)
    with s1:
        loy = filt.groupby("Loyalty_Status").agg(
            Avg_CLV=("CLV", "mean"), Avg_ROAS=("ROAS", "mean"),
            Total_Revenue=("Total_Revenue", "sum"), Count=("CLV", "count"),
        ).reset_index()
        loy_order = ["New", "Returning", "Loyal", "VIP"]
        loy["Loyalty_Status"] = pd.Categorical(loy["Loyalty_Status"], categories=loy_order, ordered=True)
        loy = loy.sort_values("Loyalty_Status")

        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Bar(x=loy["Loyalty_Status"], y=loy["Total_Revenue"],
                             name="Total Revenue", marker_color="#38bdf8",
                             text=[f"${v:,.0f}" for v in loy["Total_Revenue"]],
                             textposition="outside"), secondary_y=False)
        fig.add_trace(go.Scatter(x=loy["Loyalty_Status"], y=loy["Avg_ROAS"],
                                 name="Avg ROAS", mode="lines+markers+text",
                                 line=dict(color="#f59e0b", width=3),
                                 text=[f"{v:.2f}" for v in loy["Avg_ROAS"]],
                                 textposition="top center"), secondary_y=True)
        fig.update_layout(title="Revenue & ROAS by Loyalty Status")
        fig.update_yaxes(title_text="Total Revenue ($)", secondary_y=False)
        fig.update_yaxes(title_text="Avg ROAS", secondary_y=True)
        styled_layout(fig, 420)
        fig.update_layout(legend=dict(orientation="h", y=1.12))
        st.plotly_chart(fig, use_container_width=True)

    with s2:
        gen = filt.groupby("Gender").agg(
            Total_Revenue=("Total_Revenue", "sum"),
            Avg_ROAS=("ROAS", "mean"),
            Avg_CLV=("CLV", "mean"),
            Count=("ROAS", "count"),
        ).reset_index()

        fig = make_subplots(rows=1, cols=2, specs=[[{"type": "pie"}, {"type": "bar"}]],
                            subplot_titles=["Revenue Split by Gender", "Avg ROAS by Gender"])
        fig.add_trace(go.Pie(labels=gen["Gender"], values=gen["Total_Revenue"],
                             hole=0.45, marker_colors=["#38bdf8", "#f472b6", "#a78bfa"]),
                      row=1, col=1)
        fig.add_trace(go.Bar(x=gen["Gender"], y=gen["Avg_ROAS"],
                             marker_color=["#38bdf8", "#f472b6", "#a78bfa"],
                             text=[f"{v:.2f}" for v in gen["Avg_ROAS"]],
                             textposition="outside", showlegend=False),
                      row=1, col=2)
        styled_layout(fig, 420)
        fig.update_layout(title_text="Gender Breakdown")
        st.plotly_chart(fig, use_container_width=True)

    s3, s4 = st.columns(2)
    with s3:
        rec = filt.groupby("Recency_Tier").agg(
            Total_Revenue=("Total_Revenue", "sum"),
            Avg_ROAS=("ROAS", "mean"), Count=("ROAS", "count"),
        ).reset_index()
        rec_order = ["Active", "Warm", "Cooling", "Dormant"]
        rec["Recency_Tier"] = pd.Categorical(rec["Recency_Tier"], categories=rec_order, ordered=True)
        rec = rec.sort_values("Recency_Tier")

        fig = px.bar(rec, x="Recency_Tier", y="Total_Revenue",
                     color="Avg_ROAS", color_continuous_scale="Emrld",
                     text_auto=",.0f", title="Revenue by Recency Tier")
        styled_layout(fig, 380)
        st.plotly_chart(fig, use_container_width=True)

    with s4:
        pay = filt.groupby("Payment_Method").agg(
            Avg_ROAS=("ROAS", "mean"), Avg_AOV=("AOV", "mean"),
            Total_Revenue=("Total_Revenue", "sum"),
        ).reset_index().sort_values("Avg_ROAS", ascending=True)

        fig = px.bar(pay, x="Avg_ROAS", y="Payment_Method", orientation="h",
                     color="Avg_AOV", color_continuous_scale="Plasma",
                     text_auto=".2f", title="ROAS by Payment Method")
        styled_layout(fig, 380)
        fig.update_layout(coloraxis_colorbar_title="AOV ($)")
        st.plotly_chart(fig, use_container_width=True)

    s5, s6 = st.columns(2)
    with s5:
        sea = filt.groupby("Seasonality").agg(
            Total_Revenue=("Total_Revenue", "sum"),
            Avg_ROAS=("ROAS", "mean"),
        ).reset_index().sort_values("Total_Revenue", ascending=False)

        fig = px.bar(sea, x="Seasonality", y="Total_Revenue",
                     color="Seasonality", text_auto=",.0f",
                     color_discrete_sequence=["#f59e0b", "#38bdf8", "#10b981"],
                     title="Revenue by Seasonality")
        styled_layout(fig, 380)
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with s6:
        promo = filt.groupby("Promotion_Sensitivity").agg(
            Avg_ROAS=("ROAS", "mean"),
            Avg_Discount=("Discount_Usage_Rate", "mean"),
            Count=("ROAS", "count"),
        ).reset_index()
        promo_order = ["Low", "Medium", "High"]
        promo["Promotion_Sensitivity"] = pd.Categorical(
            promo["Promotion_Sensitivity"], categories=promo_order, ordered=True)
        promo = promo.sort_values("Promotion_Sensitivity")

        fig = px.bar(promo, x="Promotion_Sensitivity", y="Avg_ROAS",
                     color="Avg_Discount", color_continuous_scale="OrRd",
                     text_auto=".2f", title="ROAS by Promotion Sensitivity")
        styled_layout(fig, 380)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown(
        '<div class="insight-box"><strong>Insight:</strong> '
        'VIP customers deliver the highest ROAS and CLV. '
        'Dormant customers still hold significant revenue, suggesting win-back campaigns are worthwhile. '
        'Gender shows near-equal distribution &mdash; campaigns need not be heavily gender-targeted.</div>',
        unsafe_allow_html=True,
    )


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — Churn & Engagement
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[4]:
    st.markdown('<div class="section-header"><h3>Churn Risk & Engagement Analysis</h3></div>', unsafe_allow_html=True)

    e1, e2 = st.columns(2)
    with e1:
        sample1 = filt.sample(n=min(5000, len(filt)), random_state=42)
        fig = px.scatter(sample1, x="Engagement_Score", y="Churn_Probability",
                         color="Loyalty_Status", opacity=0.4, size="CLV",
                         size_max=12, color_discrete_sequence=px.colors.qualitative.Bold,
                         title="Churn Probability vs Engagement (sized by CLV)")
        styled_layout(fig, 450)
        fig.update_layout(legend=dict(orientation="h", y=-0.12))
        st.plotly_chart(fig, use_container_width=True)

    with e2:
        sample2 = filt.sample(n=min(5000, len(filt)), random_state=7)
        fig = px.scatter(sample2, x="CLV", y="Total_Revenue",
                         color="Churn_Risk", opacity=0.4,
                         color_discrete_map={"High": "#ef4444", "Medium": "#f59e0b", "Low": "#10b981"},
                         title="CLV vs Revenue (colored by Churn Risk)")
        styled_layout(fig, 450)
        fig.update_layout(legend=dict(orientation="h", y=-0.12))
        st.plotly_chart(fig, use_container_width=True)

    e3, e4 = st.columns(2)
    with e3:
        if "Engagement_Tier" in filt.columns:
            eng = filt.groupby("Engagement_Tier").agg(
                Avg_ROAS=("ROAS", "mean"),
                Avg_Churn=("Churn_Probability", "mean"),
                Total_Revenue=("Total_Revenue", "sum"),
                Count=("ROAS", "count"),
            ).reset_index()
            eng_order = ["Low", "Medium", "High"]
            eng["Engagement_Tier"] = pd.Categorical(eng["Engagement_Tier"], categories=eng_order, ordered=True)
            eng = eng.sort_values("Engagement_Tier")

            fig = make_subplots(specs=[[{"secondary_y": True}]])
            fig.add_trace(go.Bar(x=eng["Engagement_Tier"], y=eng["Total_Revenue"],
                                 name="Total Revenue", marker_color="#38bdf8",
                                 text=[f"${v:,.0f}" for v in eng["Total_Revenue"]],
                                 textposition="outside"), secondary_y=False)
            fig.add_trace(go.Scatter(x=eng["Engagement_Tier"], y=eng["Avg_Churn"],
                                     name="Avg Churn Prob", mode="lines+markers+text",
                                     line=dict(color="#ef4444", width=3),
                                     text=[f"{v:.2f}" for v in eng["Avg_Churn"]],
                                     textposition="top center"), secondary_y=True)
            fig.update_layout(title="Revenue & Churn by Engagement Tier")
            fig.update_yaxes(title_text="Revenue ($)", secondary_y=False)
            fig.update_yaxes(title_text="Avg Churn Prob", secondary_y=True)
            styled_layout(fig, 420)
            fig.update_layout(legend=dict(orientation="h", y=1.12))
            st.plotly_chart(fig, use_container_width=True)

    with e4:
        if "Churn_Risk" in filt.columns:
            churn_summary = filt.groupby("Churn_Risk").agg(
                Total_Revenue=("Total_Revenue", "sum"),
                Avg_CLV=("CLV", "mean"),
                Count=("ROAS", "count"),
            ).reset_index()
            churn_order = ["Low", "Medium", "High"]
            churn_summary["Churn_Risk"] = pd.Categorical(
                churn_summary["Churn_Risk"], categories=churn_order, ordered=True)
            churn_summary = churn_summary.sort_values("Churn_Risk")

            fig = px.bar(churn_summary, x="Churn_Risk", y="Total_Revenue",
                         color="Churn_Risk",
                         color_discrete_map={"High": "#ef4444", "Medium": "#f59e0b", "Low": "#10b981"},
                         text_auto=",.0f", title="Revenue at Risk by Churn Level")
            styled_layout(fig, 420)
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

    with st.expander("High-Value Customers at Churn Risk"):
        at_risk = filt[
            (filt["Loyalty_Status"].isin(["VIP", "Loyal"])) &
            (filt["Churn_Probability"] >= 0.7)
        ].sort_values("CLV", ascending=False).head(20)
        if not at_risk.empty:
            st.dataframe(
                at_risk[["Region", "Shopping_Category", "Loyalty_Status",
                         "CLV", "Total_Revenue", "ROAS", "Churn_Probability",
                         "Engagement_Score"]].style.format({
                    "CLV": "${:,.0f}", "Total_Revenue": "${:,.0f}",
                    "ROAS": "{:.2f}", "Churn_Probability": "{:.2f}",
                    "Engagement_Score": "{:.1f}",
                }),
                use_container_width=True, hide_index=True,
            )
            total_at_risk = at_risk["Total_Revenue"].sum()
            st.markdown(f'<div class="insight-box"><strong>Alert:</strong> '
                        f'These top 20 at-risk VIP/Loyal customers represent '
                        f'<strong>${total_at_risk:,.0f}</strong> in revenue.</div>',
                        unsafe_allow_html=True)
        else:
            st.info("No VIP/Loyal customers with churn probability >= 0.7 in current filter.")


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5 — Business Insights
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[5]:
    st.markdown('<div class="section-header"><h3>Data-Driven Business Insights & Recommendations</h3></div>', unsafe_allow_html=True)

    best_reg = filt.groupby("Region")["ROAS"].mean().idxmax()
    best_cat = filt.groupby("Shopping_Category")["ROAS"].mean().idxmax()
    best_budget = filt.groupby("Ad_Budget_Allocation")["Total_Revenue"].sum().idxmax()
    worst_reg = filt.groupby("Region")["ROAS"].mean().idxmin()

    i1, i2 = st.columns(2)
    with i1:
        st.markdown("### Top Performers")
        st.markdown(
            f'<div class="insight-box"><strong>Best Region:</strong> {best_reg} '
            f'(ROAS {filt[filt["Region"]==best_reg]["ROAS"].mean():.2f}x)</div>',
            unsafe_allow_html=True)
        st.markdown(
            f'<div class="insight-box"><strong>Best Category:</strong> {best_cat} '
            f'(ROAS {filt[filt["Shopping_Category"]==best_cat]["ROAS"].mean():.2f}x)</div>',
            unsafe_allow_html=True)
        st.markdown(
            f'<div class="insight-box"><strong>Top Revenue Tier:</strong> {best_budget} '
            f'(${filt[filt["Ad_Budget_Allocation"]==best_budget]["Total_Revenue"].sum():,.0f})</div>',
            unsafe_allow_html=True)

    with i2:
        st.markdown("### Recommendations")
        st.markdown(
            f'<div class="insight-box"><strong>1. Shift Budget:</strong> '
            f'Reduce spending in {worst_reg} region; redirect to {best_reg} for higher ROAS.</div>',
            unsafe_allow_html=True)
        st.markdown(
            '<div class="insight-box"><strong>2. Focus on High Tier:</strong> '
            '"High" budget allocation drives &gt;99% of revenue. Consolidate fragmented Medium/Low spending.</div>',
            unsafe_allow_html=True)
        st.markdown(
            '<div class="insight-box"><strong>3. Retention First:</strong> '
            'VIP/Loyal customers with high churn probability represent millions in at-risk CLV. '
            'Launch targeted retention campaigns immediately.</div>',
            unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### Best Category per Region")
    best_cr = filt.groupby(["Region", "Shopping_Category"]).agg(
        Avg_ROAS=("ROAS", "mean"), Total_Revenue=("Total_Revenue", "sum"),
    ).reset_index()
    idx = best_cr.groupby("Region")["Avg_ROAS"].idxmax()
    best_table = best_cr.loc[idx].sort_values("Avg_ROAS", ascending=False)

    fig = px.bar(best_table, x="Region", y="Avg_ROAS", color="Shopping_Category",
                 text_auto=".3f", color_discrete_sequence=px.colors.qualitative.Set2,
                 title="Best Category per Region (by ROAS)")
    styled_layout(fig, 380)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Decision Matrix")
    decisions = pd.DataFrame({
        "Decision": [
            "Concentrate budget in High allocation tier",
            f"Prioritize {best_reg} region for campaigns",
            f"Lead with {best_cat} category promotions",
            "Launch churn prevention for at-risk VIPs",
            "Reduce CAC in underperforming regions",
        ],
        "Data Evidence": [
            "High tier: >99% of total revenue",
            f"{best_reg}: highest average ROAS",
            f"{best_cat}: best category ROAS",
            "VIP/Loyal with churn > 0.7 hold significant CLV",
            f"{worst_reg}: lowest ROAS but similar CAC",
        ],
        "Expected Impact": [
            "Eliminate negative-profit Medium/Low spending",
            "10-20% lift in campaign ROI",
            "Higher conversion per dollar spent",
            "Prevent millions in CLV erosion",
            "Improve overall portfolio efficiency",
        ],
    })
    st.dataframe(decisions, use_container_width=True, hide_index=True)


# ── Footer ───────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    f"<p style='text-align:center; color:#64748b; font-size:0.85rem;'>"
    f"Showing <strong>{len(filt):,}</strong> of {len(df):,} records &bull; "
    f"Pipeline: PySpark &bull; Dashboard: Streamlit + Plotly &bull; "
    f"BDCCT Individual Assignment</p>",
    unsafe_allow_html=True,
)
