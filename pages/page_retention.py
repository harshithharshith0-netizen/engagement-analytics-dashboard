"""Retention Strength Assessment Page."""
import streamlit as st
import pandas as pd
from utils.charts import (sticky_vs_non_sticky, rsi_by_engagement_profile,
                           churn_by_tenure_band, engagement_threshold_line)


def render(df: pd.DataFrame, kpis: dict):
    st.markdown("# 🔒 Retention Strength Assessment")
    st.markdown("<p style='color:#a0a8c0;'>Defining sticky customer profiles, measuring churn stability, and identifying engagement thresholds.</p>",
                unsafe_allow_html=True)
    st.markdown("---")

    # ── KPI Cards ────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🔒 Sticky Customers",    f"{kpis['sticky_customer_count']:,}")
    c2.metric("Sticky Churn Rate",      f"{kpis['sticky_customer_churn']}%")
    c3.metric("Overall Churn Rate",     f"{kpis['churn_rate']}%")
    c4.metric("Avg RSI Score",          f"{kpis['relationship_strength_index']}/100")

    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["🔒 Sticky Profiles", "📈 Engagement Threshold", "⏳ Tenure Analysis"])

    with tab1:
        st.markdown("### What is a Sticky Customer?")
        st.markdown("""
        <div style='background:#1A1F2E; border-left:4px solid #2ecc71; border-radius:8px; padding:14px 18px; margin-bottom:16px;'>
        A <b style='color:#2ecc71;'>Sticky Customer</b> is defined as someone who is:
        <ul style='color:#d1d5db; margin-top:8px;'>
            <li>✅ An <b>active member</b> (IsActiveMember = 1)</li>
            <li>✅ Holds <b>exactly 2 products</b> (optimal engagement zone)</li>
            <li>✅ Has been with the bank for <b>5 or more years</b> (tenure ≥ 5)</li>
            <li>✅ Has a <b>credit card</b> (HasCrCard = 1)</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Sticky vs Non-Sticky Churn Rate")
            st.pyplot(sticky_vs_non_sticky(df), use_container_width=True)
        with col2:
            st.markdown("#### RSI by Engagement Profile")
            st.pyplot(rsi_by_engagement_profile(df), use_container_width=True)

        st.markdown("---")
        sticky     = df[df["IsStickyCustomer"]==1]
        non_sticky = df[df["IsStickyCustomer"]==0]
        st.markdown("#### Sticky vs Non-Sticky Comparison")
        comp = pd.DataFrame({
            "Metric": ["Count", "Churn Rate", "Avg Balance", "Avg Products",
                       "Avg Tenure", "Avg RSI", "Avg Age"],
            "Sticky Customers": [
                f"{len(sticky):,}",
                f"{sticky['Exited'].mean()*100:.1f}%",
                f"€{sticky['Balance'].mean():,.0f}",
                f"{sticky['NumOfProducts'].mean():.2f}",
                f"{sticky['Tenure'].mean():.1f} yrs",
                f"{sticky['RelationshipStrengthIndex'].mean():.1f}",
                f"{sticky['Age'].mean():.1f}",
            ],
            "Non-Sticky Customers": [
                f"{len(non_sticky):,}",
                f"{non_sticky['Exited'].mean()*100:.1f}%",
                f"€{non_sticky['Balance'].mean():,.0f}",
                f"{non_sticky['NumOfProducts'].mean():.2f}",
                f"{non_sticky['Tenure'].mean():.1f} yrs",
                f"{non_sticky['RelationshipStrengthIndex'].mean():.1f}",
                f"{non_sticky['Age'].mean():.1f}",
            ]
        })
        st.dataframe(comp, use_container_width=True, height=290)

    with tab2:
        st.markdown("#### Engagement Threshold Analysis")
        st.markdown("At what RSI score does churn risk drop significantly?")
        st.pyplot(engagement_threshold_line(df), use_container_width=True)

        st.markdown("---")
        st.markdown("#### RSI Score Bands — Churn Rates")
        rsi_bands = pd.cut(df["RelationshipStrengthIndex"],
                           bins=[0, 25, 40, 55, 70, 100],
                           labels=["Very Low (0-25)", "Low (25-40)",
                                   "Medium (40-55)", "High (55-70)", "Very High (70+)"])
        band_stats = df.groupby(rsi_bands, observed=True)["Exited"].agg(["mean","count"]).reset_index()
        band_stats.columns = ["RSI Band", "Churn Rate", "Customers"]
        band_stats["Churn Rate"] = band_stats["Churn Rate"].map("{:.1%}".format)
        st.dataframe(band_stats, use_container_width=True)

        st.info("💡 **Key Threshold:** Customers with RSI above 55 show significantly lower churn rates. Target is to move customers from below 40 → above 55 through engagement programmes.")

    with tab3:
        st.markdown("#### Churn Rate by Tenure Band")
        st.pyplot(churn_by_tenure_band(df), use_container_width=True)

        st.markdown("---")
        st.markdown("#### Tenure Band Statistics")
        tenure_stats = []
        for band in ["New (0-2)", "Growing (3-5)", "Established (6-7)", "Loyal (8-10)"]:
            sub = df[df["TenureBand"]==band]
            if len(sub) == 0: continue
            tenure_stats.append({
                "Tenure Band":  band,
                "Customers":    len(sub),
                "Churn Rate":   f"{sub['Exited'].mean()*100:.1f}%",
                "Active %":     f"{sub['IsActiveMember'].mean()*100:.1f}%",
                "Avg Products": f"{sub['NumOfProducts'].mean():.2f}",
                "Avg Balance":  f"€{sub['Balance'].mean():,.0f}",
                "Avg RSI":      f"{sub['RelationshipStrengthIndex'].mean():.1f}",
            })
        st.dataframe(pd.DataFrame(tenure_stats), use_container_width=True)

        st.markdown("---")
        st.markdown("#### Retention Strategy by Tenure")
        strategies = [
            ("⭐", "New (0-2 years)",        "#4F8BF9", "Onboarding focus. Offer second product within first 6 months. Assign relationship manager for first 90 days."),
            ("📈", "Growing (3-5 years)",    "#2ecc71", "Engagement deepening. Cross-sell credit card or savings product. Reward loyalty milestones."),
            ("🏆", "Established (6-7 yrs)", "#f39c12", "Maintenance mode. Ensure activity levels stay high. Check for silent disengagement signals."),
            ("💎", "Loyal (8-10 years)",     "#9b59b6", "Premium treatment. Offer exclusive benefits, priority service, and senior banking programme if aged 50+."),
        ]
        for icon, tenure, color, strategy in strategies:
            st.markdown(
                f"""<div style='background:#1A1F2E; border-left:4px solid {color};
                border-radius:8px; padding:12px 16px; margin-bottom:8px;'>
                <b style='color:{color};'>{icon} {tenure}</b><br>
                <span style='color:#d1d5db; font-size:13px;'>{strategy}</span>
                </div>""", unsafe_allow_html=True
            )
