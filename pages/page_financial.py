"""Financial Commitment vs Engagement Analysis Page."""
import streamlit as st
import pandas as pd
from utils.charts import (balance_activity_heatmap, salary_balance_scatter,
                           high_value_disengaged_analysis, premium_churn_by_balance_tier)


def render(df: pd.DataFrame, kpis: dict):
    st.markdown("# 💰 Financial Commitment vs Engagement Analysis")
    st.markdown("<p style='color:#a0a8c0;'>Does high balance guarantee loyalty? How does salary relate to engagement?</p>",
                unsafe_allow_html=True)
    st.markdown("---")

    # ── KPI Cards ────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    zero_bal = df[df["Balance"] == 0]
    high_bal = df[df["Balance"] > df["Balance"].median()]
    c1.metric("High-Balance Disengagement %", f"{kpis['high_bal_disengagement_rate']}%")
    c2.metric("High-Value Disengaged Count",  f"{kpis['high_value_disengaged_count']:,}")
    c3.metric("HVD Churn Rate",               f"{kpis['high_value_disengaged_churn']}%",
              delta_color="inverse")
    c4.metric("Zero-Balance Churn Rate",      f"{zero_bal['Exited'].mean()*100:.1f}%",
              delta_color="inverse")

    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["🔥 Balance vs Activity", "💸 Salary-Balance Mismatch", "💎 Premium Customers"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Churn Rate — Balance Tier × Activity")
            st.pyplot(balance_activity_heatmap(df), use_container_width=True)
            st.caption("High-balance inactive customers = hidden premium churn risk.")
        with col2:
            st.markdown("#### Churn Rate by Balance Tier")
            st.pyplot(premium_churn_by_balance_tier(df), use_container_width=True)

        st.markdown("---")
        st.markdown("#### Balance Tier Statistics")
        bal_stats = []
        for tier in ["Zero", "Low", "Medium", "High", "Very High"]:
            sub = df[df["BalanceTier"]==tier]
            if len(sub) == 0: continue
            bal_stats.append({
                "Balance Tier":    tier,
                "Customers":       len(sub),
                "Churn Rate":      f"{sub['Exited'].mean()*100:.1f}%",
                "Active %":        f"{sub['IsActiveMember'].mean()*100:.1f}%",
                "Avg Products":    f"{sub['NumOfProducts'].mean():.2f}",
                "Avg Salary":      f"€{sub['EstimatedSalary'].mean():,.0f}",
                "Avg RSI":         f"{sub['RelationshipStrengthIndex'].mean():.1f}",
            })
        st.dataframe(pd.DataFrame(bal_stats), use_container_width=True)

    with tab2:
        st.markdown("#### Salary vs Balance Scatter — Churn Mapping")
        st.pyplot(salary_balance_scatter(df), use_container_width=True)
        st.caption("Each dot = 1 customer. Green = retained, Red = churned. Clustered red in high-balance + inactive zones.")

        st.markdown("---")
        st.markdown("#### Salary-Balance Mismatch Detection")
        st.markdown("Customers with **high salary but zero balance** — potential disengagement signal:")

        mismatch = df[
            (df["EstimatedSalary"] > df["EstimatedSalary"].median()) &
            (df["Balance"] == 0)
        ][["Age","Geography","Gender","NumOfProducts","IsActiveMember",
           "EstimatedSalary","Balance","Exited","EngagementProfile"]].copy()
        mismatch["EstimatedSalary"] = mismatch["EstimatedSalary"].map("€{:,.0f}".format)
        mismatch["Churn"] = mismatch["Exited"].map({0:"✅ Retained", 1:"🔴 Churned"})
        mismatch = mismatch.drop(columns=["Exited"])

        st.metric("Mismatch Customers", f"{len(mismatch):,}",
                  help="High salary but zero balance")
        st.dataframe(mismatch.head(50), use_container_width=True, height=300)

    with tab3:
        st.markdown("#### High-Value Disengaged Customer Analysis")
        col1, col2 = st.columns(2)
        with col1:
            st.pyplot(high_value_disengaged_analysis(df), use_container_width=True)
        with col2:
            hvd = df[df["IsHighValueDisengaged"]==1]
            st.markdown("**High-Value Disengaged Profile:**")
            st.markdown(f"""
            <div style='background:#1A1F2E; border-radius:10px; padding:16px;'>
            <p style='color:#f39c12; font-size:14px; margin:4px 0;'>👥 Count: <b>{len(hvd):,} customers</b></p>
            <p style='color:#e74c3c; font-size:14px; margin:4px 0;'>📉 Churn Rate: <b>{hvd['Exited'].mean()*100:.1f}%</b></p>
            <p style='color:#4F8BF9; font-size:14px; margin:4px 0;'>💶 Avg Balance: <b>€{hvd['Balance'].mean():,.0f}</b></p>
            <p style='color:#2ecc71; font-size:14px; margin:4px 0;'>💰 Avg Salary: <b>€{hvd['EstimatedSalary'].mean():,.0f}</b></p>
            <p style='color:#9b59b6; font-size:14px; margin:4px 0;'>📦 Avg Products: <b>{hvd['NumOfProducts'].mean():.2f}</b></p>
            <p style='color:#1abc9c; font-size:14px; margin:4px 0;'>🎂 Avg Age: <b>{hvd['Age'].mean():.1f} yrs</b></p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("#### 🚨 At-Risk Premium Customer List")
        st.caption("These customers have high balance AND high salary but are inactive — immediate priority.")
        hvd_display = df[df["IsHighValueDisengaged"]==1][
            ["Age","Geography","Gender","Balance","EstimatedSalary",
             "NumOfProducts","Tenure","Exited","EngagementProfile"]
        ].copy().sort_values("Balance", ascending=False)
        hvd_display["Balance"] = hvd_display["Balance"].map("€{:,.0f}".format)
        hvd_display["EstimatedSalary"] = hvd_display["EstimatedSalary"].map("€{:,.0f}".format)
        hvd_display["Status"] = hvd_display["Exited"].map({0:"✅ Retained", 1:"🔴 Churned"})
        hvd_display = hvd_display.drop(columns=["Exited"]).reset_index(drop=True)
        st.dataframe(hvd_display.head(100), use_container_width=True, height=380)

        csv = df[df["IsHighValueDisengaged"]==1].to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download High-Value Disengaged List (CSV)",
                           csv, "high_value_disengaged.csv", "text/csv")
