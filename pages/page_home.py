"""Home & KPI Overview Page."""
import streamlit as st
import pandas as pd
from utils.charts import (engagement_profile_donut, churn_by_engagement_profile,
                           active_vs_inactive_comparison, kpi_gauge_bar)


def render(df: pd.DataFrame, kpis: dict):
    st.markdown("# 📊 Customer Engagement & Product Utilization Analytics")
    st.markdown("<p style='color:#a0a8c0; font-size:15px;'>Retention Strategy Dashboard — European Bank Dataset (10,000 Customers · 2025)</p>",
                unsafe_allow_html=True)
    st.markdown("---")

    # ── KPI Cards Row 1 ──────────────────────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("👥 Total Customers",   f"{kpis['total_customers']:,}")
    c2.metric("📉 Churn Rate",        f"{kpis['churn_rate']}%",
              delta="-target: <15%", delta_color="inverse")
    c3.metric("⚡ Active Members",    f"{kpis['active_customers']:,}")
    c4.metric("😴 Inactive Members",  f"{kpis['inactive_customers']:,}")
    c5.metric("💎 High-Value Disengaged", f"{kpis['high_value_disengaged_count']:,}")

    st.markdown("---")

    # ── KPI Cards Row 2 ──────────────────────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("🔒 Sticky Customers",       f"{kpis['sticky_customer_count']:,}")
    c2.metric("📊 Engagement Ret. Ratio",  f"{kpis['engagement_retention_ratio']}x")
    c3.metric("📦 Product Depth Index",    f"{kpis['product_depth_index']}%")
    c4.metric("⚡ Active Churn Rate",      f"{kpis['active_churn_rate']}%",
              delta_color="inverse")
    c5.metric("😴 Inactive Churn Rate",    f"{kpis['inactive_churn_rate']}%",
              delta_color="inverse")

    st.markdown("---")

    # ── Charts Row ───────────────────────────────────────────────────────────
    col1, col2, col3 = st.columns([1.2, 1.4, 1.2])
    with col1:
        st.markdown("#### Engagement Profiles")
        st.pyplot(engagement_profile_donut(df), use_container_width=True)
    with col2:
        st.markdown("#### Churn Rate by Profile")
        st.pyplot(churn_by_engagement_profile(df), use_container_width=True)
    with col3:
        st.markdown("#### Active vs Inactive")
        st.pyplot(active_vs_inactive_comparison(df), use_container_width=True)

    st.markdown("---")

    # ── KPI Gauge Bars ────────────────────────────────────────────────────────
    col1, col2 = st.columns([1.4, 1])
    with col1:
        st.markdown("#### KPI Dashboard")
        st.pyplot(kpi_gauge_bar(kpis), use_container_width=True)
    with col2:
        st.markdown("#### KPI Reference Table")
        kpi_table = {
            "KPI": [
                "Engagement Retention Ratio",
                "Product Depth Index",
                "High-Balance Disengagement %",
                "CC Stickiness Score",
                "Relationship Strength Index",
            ],
            "Value": [
                f"{kpis['engagement_retention_ratio']}x",
                f"{kpis['product_depth_index']}%",
                f"{kpis['high_bal_disengagement_rate']}%",
                f"{kpis['cc_stickiness_score']}",
                f"{kpis['relationship_strength_index']}",
            ],
            "Meaning": [
                "Active retain better than inactive",
                "Avg product utilization depth",
                "High-balance inactive churn risk",
                "Card ownership loyalty strength",
                "Combined engagement score",
            ]
        }
        st.dataframe(pd.DataFrame(kpi_table), use_container_width=True, height=230)

    st.markdown("---")

    # ── Key Insights ─────────────────────────────────────────────────────────
    st.markdown("#### 🔍 Key Findings at a Glance")
    insights = [
        ("⚡", "Engagement Gap",
         f"Active members churn at **{kpis['active_churn_rate']}%** vs **{kpis['inactive_churn_rate']}%** for inactive — a **{round(kpis['inactive_churn_rate']/kpis['active_churn_rate'],1)}x** difference"),
        ("💎", "Premium Risk",
         f"**{kpis['high_value_disengaged_count']}** high-value customers are disengaged — churning at **{kpis['high_value_disengaged_churn']}%**"),
        ("🔒", "Sticky Customers",
         f"**{kpis['sticky_customer_count']}** sticky customers churn at just **{kpis['sticky_customer_churn']}%**"),
        ("📦", "Product Paradox",
         "Customers with **2 products** have lowest churn. **3-4 products** = over 80% churn"),
        ("📊", "RSI Insight",
         f"Average Relationship Strength Index is **{kpis['relationship_strength_index']}/100** — room for improvement"),
        ("🌍", "Geography",
         "Germany has **32.4% churn** — disengagement concentrated in inactive high-balance segment"),
    ]
    c1, c2, c3 = st.columns(3)
    for i, (icon, title, msg) in enumerate(insights):
        col = [c1, c2, c3][i % 3]
        with col:
            st.markdown(
                f"""<div style='background:#1A1F2E; border-left:4px solid #4F8BF9;
                border-radius:8px; padding:12px 14px; margin-bottom:10px;'>
                <span style='font-size:18px'>{icon}</span>
                <b style='color:#4F8BF9;'> {title}</b><br>
                <span style='color:#d1d5db; font-size:13px;'>{msg}</span>
                </div>""", unsafe_allow_html=True
            )
