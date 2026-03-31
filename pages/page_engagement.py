"""Engagement Profiling Page."""
import streamlit as st
import pandas as pd
from utils.charts import (engagement_profile_donut, churn_by_engagement_profile,
                           rsi_distribution, rsi_by_engagement_profile,
                           geography_engagement_heatmap)
from utils.charts import PROFILE_COLORS


def render(df: pd.DataFrame, kpis: dict):
    st.markdown("# 👥 Customer Engagement Profiling")
    st.markdown("<p style='color:#a0a8c0;'>Classification of customers into 4 engagement profiles based on activity and product usage.</p>",
                unsafe_allow_html=True)
    st.markdown("---")

    # ── Profile definitions ───────────────────────────────────────────────────
    st.markdown("### 📋 Engagement Profile Definitions")
    c1, c2, c3, c4 = st.columns(4)
    profiles = [
        ("🟢", "Active Engaged",        "#2ecc71", "Active member + 2 or more products", "Lowest churn risk — ideal profile"),
        ("🟠", "Inactive High-Balance", "#f39c12", "Inactive + balance above median",    "Silent churn risk — premium danger"),
        ("🔵", "Active Low-Product",    "#4F8BF9", "Active member + only 1 product",     "Growth opportunity — upsell target"),
        ("🔴", "Inactive Disengaged",   "#e74c3c", "Inactive + low product usage",        "Highest churn risk — urgent action"),
    ]
    for col, (icon, name, color, defn, risk) in zip([c1, c2, c3, c4], profiles):
        count = len(df[df["EngagementProfile"] == name])
        churn = df[df["EngagementProfile"] == name]["Exited"].mean() * 100
        with col:
            st.markdown(
                f"""<div style='background:#1A1F2E; border-top:4px solid {color};
                border-radius:10px; padding:14px; text-align:center; margin-bottom:10px;'>
                <span style='font-size:22px;'>{icon}</span><br>
                <b style='color:{color}; font-size:13px;'>{name}</b><br>
                <span style='color:#a0a8c0; font-size:11px;'>{defn}</span><br><br>
                <span style='color:#FFFFFF; font-size:20px; font-weight:700;'>{count:,}</span>
                <span style='color:#a0a8c0; font-size:11px;'> customers</span><br>
                <span style='color:{color}; font-size:16px; font-weight:700;'>{churn:.1f}%</span>
                <span style='color:#a0a8c0; font-size:11px;'> churn rate</span><br>
                <span style='color:#d1d5db; font-size:11px; font-style:italic;'>{risk}</span>
                </div>""", unsafe_allow_html=True
            )

    st.markdown("---")
    tab1, tab2, tab3 = st.tabs(["📊 Profile Analysis", "🔗 RSI Analysis", "🌍 Geography Breakdown"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Profile Distribution")
            st.pyplot(engagement_profile_donut(df), use_container_width=True)
        with col2:
            st.markdown("#### Churn Rate by Profile")
            st.pyplot(churn_by_engagement_profile(df), use_container_width=True)

        st.markdown("---")
        st.markdown("#### Detailed Profile Statistics")
        rows = []
        for profile in ["Active Engaged", "Active Low-Product", "Inactive High-Balance", "Inactive Disengaged"]:
            sub = df[df["EngagementProfile"] == profile]
            rows.append({
                "Profile":          profile,
                "Count":            len(sub),
                "% of Total":       f"{len(sub)/len(df)*100:.1f}%",
                "Churn Rate":       f"{sub['Exited'].mean()*100:.1f}%",
                "Avg Balance":      f"€{sub['Balance'].mean():,.0f}",
                "Avg Products":     f"{sub['NumOfProducts'].mean():.2f}",
                "Avg RSI":          f"{sub['RelationshipStrengthIndex'].mean():.1f}",
                "Avg Tenure (yrs)": f"{sub['Tenure'].mean():.1f}",
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True, height=200)

    with tab2:
        st.markdown("#### Relationship Strength Index (RSI) Analysis")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("##### RSI Distribution by Churn Status")
            st.pyplot(rsi_distribution(df), use_container_width=True)
            st.caption("Higher RSI customers are significantly less likely to churn.")
        with col2:
            st.markdown("##### Average RSI by Engagement Profile")
            st.pyplot(rsi_by_engagement_profile(df), use_container_width=True)

        st.markdown("---")
        st.markdown("#### RSI Breakdown Table")
        rsi_rows = []
        for profile in ["Active Engaged", "Active Low-Product", "Inactive High-Balance", "Inactive Disengaged"]:
            sub = df[df["EngagementProfile"] == profile]
            rsi_rows.append({
                "Profile":   profile,
                "Avg RSI":   round(sub["RelationshipStrengthIndex"].mean(), 2),
                "Min RSI":   round(sub["RelationshipStrengthIndex"].min(), 2),
                "Max RSI":   round(sub["RelationshipStrengthIndex"].max(), 2),
                "Churn Rate": f"{sub['Exited'].mean()*100:.1f}%",
            })
        st.dataframe(pd.DataFrame(rsi_rows), use_container_width=True)

    with tab3:
        st.markdown("#### Churn Rate by Geography × Engagement Profile")
        st.pyplot(geography_engagement_heatmap(df), use_container_width=True)

        st.markdown("---")
        st.markdown("#### Engagement Profile Distribution by Geography")
        geo_profile = df.groupby(["Geography","EngagementProfile"]).size().unstack(fill_value=0)
        geo_profile_pct = geo_profile.div(geo_profile.sum(axis=1), axis=0).mul(100).round(1)
        st.dataframe(geo_profile_pct.style.format("{:.1f}%")
                     .background_gradient(cmap="Blues"), use_container_width=True)
