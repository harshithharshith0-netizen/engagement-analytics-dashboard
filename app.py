"""
╔══════════════════════════════════════════════════════════════════╗
║  Customer Engagement & Product Utilization Analytics Dashboard   ║
║  Run: streamlit run app.py                                       ║
╚══════════════════════════════════════════════════════════════════╝
"""

import os, sys
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st

st.set_page_config(
    page_title="Engagement Analytics | Bank",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
.stApp { background-color: #0F1117; color: #FFFFFF; }
section[data-testid="stSidebar"] { background-color: #141824 !important; }
section[data-testid="stSidebar"] * { color: #FFFFFF !important; }
div[data-testid="metric-container"] {
    background: linear-gradient(135deg, #1A1F2E 0%, #1e2540 100%);
    border: 1px solid #2d3147; border-radius: 12px; padding: 16px 20px;
}
div[data-testid="metric-container"] label { color: #a0a8c0 !important; font-size:13px; }
div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
    color: #FFFFFF !important; font-size: 26px !important; font-weight: 700;
}
h1 { color: #4F8BF9 !important; font-weight: 800; }
h2, h3 { color: #FFFFFF !important; font-weight: 700; }
.stButton > button {
    background: linear-gradient(135deg, #4F8BF9, #764ba2);
    color: white; border: none; border-radius: 8px;
    font-weight: 600; padding: 0.5rem 1.5rem;
}
hr { border-color: #2d3147; }
.stTabs [role="tab"] { background: #1A1F2E; border-radius: 8px 8px 0 0; color: #a0a8c0; font-weight: 600; }
.stTabs [aria-selected="true"] { background: #4F8BF9 !important; color: white !important; }
</style>
""", unsafe_allow_html=True)

# ── Load data once and cache ──────────────────────────────────────────────────
from utils.data_loader import load_raw_data, engineer_features, calculate_kpis

@st.cache_data(show_spinner="📊 Loading and processing data...")
def initialise():
    df_raw  = load_raw_data()
    df      = engineer_features(df_raw)
    kpis    = calculate_kpis(df)
    return df_raw, df, kpis

df_raw, df, kpis = initialise()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding:10px 0 20px 0;'>
        <span style='font-size:38px;'>📊</span><br>
        <span style='font-size:18px; font-weight:800; color:#4F8BF9;'>Engagement Analytics</span><br>
        <span style='font-size:11px; color:#6b7280;'>European Bank · 10,000 Customers</span>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    NAV = {
        "🏠  Home & KPI Overview":          "home",
        "👥  Engagement Profiling":          "engagement",
        "📦  Product Utilization":           "products",
        "💰  Financial vs Engagement":       "financial",
        "🔒  Retention Strength":            "retention",
        "🔍  High-Value Customer Detector":  "detector",
        "📖  Project Summary":               "summary",
    }
    choice = st.radio("", list(NAV.keys()), label_visibility="collapsed")
    page   = NAV[choice]

    st.markdown("---")
    st.markdown(f"""
    <div style='font-size:12px; color:#a0a8c0; line-height:2;'>
    📉 Churn Rate: <b style='color:#e74c3c'>{kpis['churn_rate']}%</b><br>
    ⚡ Active Members: <b style='color:#2ecc71'>{kpis['active_customers']:,}</b><br>
    😴 Inactive Members: <b style='color:#f39c12'>{kpis['inactive_customers']:,}</b><br>
    💎 High-Value Disengaged: <b style='color:#e74c3c'>{kpis['high_value_disengaged_count']:,}</b><br>
    🔒 Sticky Customers: <b style='color:#2ecc71'>{kpis['sticky_customer_count']:,}</b>
    </div>
    """, unsafe_allow_html=True)

# ── Route pages ───────────────────────────────────────────────────────────────
if   page == "home":       from pages.page_home       import render; render(df, kpis)
elif page == "engagement":  from pages.page_engagement  import render; render(df, kpis)
elif page == "products":    from pages.page_products    import render; render(df, kpis)
elif page == "financial":   from pages.page_financial   import render; render(df, kpis)
elif page == "retention":   from pages.page_retention   import render; render(df, kpis)
elif page == "detector":    from pages.page_detector    import render; render(df, kpis)
elif page == "summary":     from pages.page_summary     import render; render(df, kpis)
