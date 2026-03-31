"""High-Value Disengaged Customer Detector Page."""
import streamlit as st
import pandas as pd
import numpy as np


def render(df: pd.DataFrame, kpis: dict):
    st.markdown("# 🔍 High-Value Customer Detector")
    st.markdown("<p style='color:#a0a8c0;'>Filter and identify disengaged high-value customers who need immediate retention attention.</p>",
                unsafe_allow_html=True)
    st.markdown("---")

    tab1, tab2 = st.tabs(["🎛️ Interactive Filter", "📊 Segment Explorer"])

    with tab1:
        st.markdown("### Set Your Filters")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("**Engagement Filters**")
            active_filter   = st.multiselect("Activity Status",
                                              ["Active (1)", "Inactive (0)"],
                                              default=["Inactive (0)"])
            profile_filter  = st.multiselect("Engagement Profile",
                                              df["EngagementProfile"].unique().tolist(),
                                              default=["Inactive High-Balance", "Inactive Disengaged"])
        with col2:
            st.markdown("**Financial Filters**")
            min_balance  = st.slider("Minimum Balance (€k)",  0, 250, 50)  * 1000
            min_salary   = st.slider("Minimum Salary (€k)",   0, 200, 50)  * 1000
            max_products = st.slider("Max Products Held",      1,   4,  2)
        with col3:
            st.markdown("**Demographic Filters**")
            geo_filter  = st.multiselect("Geography",
                                          df["Geography"].unique().tolist(),
                                          default=df["Geography"].unique().tolist())
            min_age     = st.slider("Minimum Age", 18, 80, 30)
            churn_only  = st.toggle("Show Churned Only", value=False)

        # Apply filters
        active_vals = []
        if "Active (1)"   in active_filter: active_vals.append(1)
        if "Inactive (0)" in active_filter: active_vals.append(0)

        filtered = df[
            (df["IsActiveMember"].isin(active_vals if active_vals else [0,1])) &
            (df["EngagementProfile"].isin(profile_filter if profile_filter else df["EngagementProfile"].unique())) &
            (df["Balance"] >= min_balance) &
            (df["EstimatedSalary"] >= min_salary) &
            (df["NumOfProducts"] <= max_products) &
            (df["Geography"].isin(geo_filter if geo_filter else df["Geography"].unique())) &
            (df["Age"] >= min_age)
        ]
        if churn_only:
            filtered = filtered[filtered["Exited"] == 1]

        # Results KPIs
        st.markdown("---")
        st.markdown(f"### Results — **{len(filtered):,}** customers match your filters")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Matched Customers",  f"{len(filtered):,}")
        c2.metric("Churn Rate",         f"{filtered['Exited'].mean()*100:.1f}%" if len(filtered) > 0 else "N/A",
                  delta_color="inverse")
        c3.metric("Avg Balance",        f"€{filtered['Balance'].mean():,.0f}" if len(filtered) > 0 else "N/A")
        c4.metric("Avg RSI Score",      f"{filtered['RelationshipStrengthIndex'].mean():.1f}" if len(filtered) > 0 else "N/A")

        if len(filtered) > 0:
            # Display table
            display = filtered[[
                "Age", "Geography", "Gender", "Balance", "EstimatedSalary",
                "NumOfProducts", "Tenure", "IsActiveMember", "HasCrCard",
                "EngagementProfile", "RelationshipStrengthIndex", "Exited"
            ]].copy().sort_values("Balance", ascending=False).reset_index(drop=True)

            display["Balance"]         = display["Balance"].map("€{:,.0f}".format)
            display["EstimatedSalary"] = display["EstimatedSalary"].map("€{:,.0f}".format)
            display["RelationshipStrengthIndex"] = display["RelationshipStrengthIndex"].round(1)
            display["Status"] = display["Exited"].map({0: "✅ Retained", 1: "🔴 Churned"})
            display["Active"] = display["IsActiveMember"].map({0: "❌ No", 1: "✅ Yes"})
            display = display.drop(columns=["Exited", "IsActiveMember"])

            st.dataframe(display.head(200), use_container_width=True, height=400)

            csv = filtered.to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Download Filtered Customer List (CSV)",
                csv, "filtered_customers.csv", "text/csv"
            )

            # Risk summary
            st.markdown("---")
            st.markdown("#### 💡 Suggested Retention Action")
            churn_rate = filtered["Exited"].mean() * 100
            if churn_rate >= 40:
                st.error(f"🔴 **HIGH RISK SEGMENT** — {churn_rate:.1f}% churn rate\n\n"
                         "Immediate outreach required. Assign relationship managers, personalise retention offers.")
            elif churn_rate >= 20:
                st.warning(f"🟡 **MEDIUM RISK SEGMENT** — {churn_rate:.1f}% churn rate\n\n"
                           "Schedule proactive engagement campaigns within 30 days.")
            else:
                st.success(f"🟢 **LOW RISK SEGMENT** — {churn_rate:.1f}% churn rate\n\n"
                           "Continue standard engagement programmes and monitor for changes.")
        else:
            st.warning("No customers match your current filter criteria. Please adjust the filters.")

    with tab2:
        st.markdown("### Segment Explorer")
        st.markdown("Compare any two segments side by side.")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Segment A**")
            seg_a_geo      = st.selectbox("Geography A", ["All"] + df["Geography"].unique().tolist(), key="a_geo")
            seg_a_active   = st.selectbox("Active Status A", ["All", "Active (1)", "Inactive (0)"], key="a_act")
            seg_a_products = st.selectbox("Products A", ["All", 1, 2, 3, 4], key="a_prod")

        with col2:
            st.markdown("**Segment B**")
            seg_b_geo      = st.selectbox("Geography B", ["All"] + df["Geography"].unique().tolist(), key="b_geo")
            seg_b_active   = st.selectbox("Active Status B", ["All", "Active (1)", "Inactive (0)"], key="b_act")
            seg_b_products = st.selectbox("Products B", ["All", 1, 2, 3, 4], key="b_prod")

        def apply_seg(df, geo, active, products):
            out = df.copy()
            if geo != "All":     out = out[out["Geography"] == geo]
            if active == "Active (1)":   out = out[out["IsActiveMember"] == 1]
            if active == "Inactive (0)": out = out[out["IsActiveMember"] == 0]
            if products != "All": out = out[out["NumOfProducts"] == products]
            return out

        seg_a = apply_seg(df, seg_a_geo, seg_a_active, seg_a_products)
        seg_b = apply_seg(df, seg_b_geo, seg_b_active, seg_b_products)

        st.markdown("---")
        comp = pd.DataFrame({
            "Metric": ["Customers", "Churn Rate", "Avg Balance", "Avg Salary",
                       "Avg Products", "Avg RSI", "Avg Age", "Active %"],
            "Segment A": [
                f"{len(seg_a):,}",
                f"{seg_a['Exited'].mean()*100:.1f}%" if len(seg_a)>0 else "N/A",
                f"€{seg_a['Balance'].mean():,.0f}"   if len(seg_a)>0 else "N/A",
                f"€{seg_a['EstimatedSalary'].mean():,.0f}" if len(seg_a)>0 else "N/A",
                f"{seg_a['NumOfProducts'].mean():.2f}" if len(seg_a)>0 else "N/A",
                f"{seg_a['RelationshipStrengthIndex'].mean():.1f}" if len(seg_a)>0 else "N/A",
                f"{seg_a['Age'].mean():.1f}" if len(seg_a)>0 else "N/A",
                f"{seg_a['IsActiveMember'].mean()*100:.1f}%" if len(seg_a)>0 else "N/A",
            ],
            "Segment B": [
                f"{len(seg_b):,}",
                f"{seg_b['Exited'].mean()*100:.1f}%" if len(seg_b)>0 else "N/A",
                f"€{seg_b['Balance'].mean():,.0f}"   if len(seg_b)>0 else "N/A",
                f"€{seg_b['EstimatedSalary'].mean():,.0f}" if len(seg_b)>0 else "N/A",
                f"{seg_b['NumOfProducts'].mean():.2f}" if len(seg_b)>0 else "N/A",
                f"{seg_b['RelationshipStrengthIndex'].mean():.1f}" if len(seg_b)>0 else "N/A",
                f"{seg_b['Age'].mean():.1f}" if len(seg_b)>0 else "N/A",
                f"{seg_b['IsActiveMember'].mean()*100:.1f}%" if len(seg_b)>0 else "N/A",
            ]
        })
        st.dataframe(comp, use_container_width=True, height=320)
