"""Product Utilization Analysis Page."""
import streamlit as st
import pandas as pd
from utils.charts import (churn_by_products, single_vs_multi_product,
                           product_depth_heatmap, product_count_distribution)


def render(df: pd.DataFrame, kpis: dict):
    st.markdown("# 📦 Product Utilization Analysis")
    st.markdown("<p style='color:#a0a8c0;'>How product count and mix affect customer retention.</p>",
                unsafe_allow_html=True)
    st.markdown("---")

    # ── KPI Cards ────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    single   = df[df["NumOfProducts"]==1]
    two_prod = df[df["NumOfProducts"]==2]
    three_p  = df[df["NumOfProducts"]>=3]
    c1.metric("1 Product Churn",  f"{single['Exited'].mean()*100:.1f}%")
    c2.metric("2 Products Churn", f"{two_prod['Exited'].mean()*100:.1f}%", delta="Optimal")
    c3.metric("3+ Products Churn",f"{three_p['Exited'].mean()*100:.1f}%", delta_color="inverse")
    c4.metric("Avg Products Held",f"{df['NumOfProducts'].mean():.2f}")

    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["📊 Churn by Products", "🔄 Product Mix", "📋 Detailed Stats"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Churn Rate by Number of Products")
            st.pyplot(churn_by_products(df), use_container_width=True)
            st.caption("⚠️ 3+ products = extreme churn signal. 2 products = optimal engagement.")
        with col2:
            st.markdown("#### Customer Count Distribution")
            st.pyplot(product_count_distribution(df), use_container_width=True)

        st.markdown("---")
        st.markdown("#### Product Count — Full Statistics")
        prod_stats = []
        for n in sorted(df["NumOfProducts"].unique()):
            sub = df[df["NumOfProducts"] == n]
            prod_stats.append({
                "Products": n,
                "Customers": len(sub),
                "% of Total": f"{len(sub)/len(df)*100:.1f}%",
                "Churn Rate": f"{sub['Exited'].mean()*100:.1f}%",
                "Retained": int((sub["Exited"]==0).sum()),
                "Churned":  int(sub["Exited"].sum()),
                "Avg Balance": f"€{sub['Balance'].mean():,.0f}",
                "Avg RSI": f"{sub['RelationshipStrengthIndex'].mean():.1f}",
            })
        st.dataframe(pd.DataFrame(prod_stats), use_container_width=True)

    with tab2:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Single vs Multi-Product Retention")
            st.pyplot(single_vs_multi_product(df), use_container_width=True)
        with col2:
            st.markdown("#### Product × Activity Churn Heatmap")
            st.pyplot(product_depth_heatmap(df), use_container_width=True)

        st.markdown("---")
        st.markdown("#### Product Type Analysis")
        df2 = df.copy()
        df2["ProductType"] = df2["NumOfProducts"].apply(
            lambda x: "Single (1)" if x==1 else ("Optimal (2)" if x==2 else "Over-Bundled (3+)")
        )
        pt = df2.groupby("ProductType").agg(
            Customers=("Exited","count"),
            Churn_Rate=("Exited","mean"),
            Avg_Balance=("Balance","mean"),
            Avg_Tenure=("Tenure","mean"),
        ).reset_index()
        pt["Churn_Rate"] = pt["Churn_Rate"].map("{:.1%}".format)
        pt["Avg_Balance"] = pt["Avg_Balance"].map("€{:,.0f}".format)
        pt["Avg_Tenure"]  = pt["Avg_Tenure"].map("{:.1f} yrs".format)
        st.dataframe(pt, use_container_width=True)

    with tab3:
        st.markdown("#### Product Depth vs Engagement Cross-Analysis")
        cross = df.groupby(["NumOfProducts","EngagementProfile"]).agg(
            Count=("Exited","count"),
            Churn_Rate=("Exited","mean")
        ).reset_index()
        cross["Churn_Rate"] = cross["Churn_Rate"].map("{:.1%}".format)
        st.dataframe(cross, use_container_width=True, height=400)

        st.markdown("---")
        st.markdown("#### Product Recommendations")
        recs = [
            ("🎯", "Single-Product Customers (27.7% churn)",
             "These customers lack depth. Proactively offer a second product (savings account, credit card) tailored to their age and balance profile.",
             "#1e3a5f", "#4F8BF9"),
            ("✅", "Two-Product Customers (7.6% churn)",
             "This is the sweet spot. Focus retention efforts on keeping these customers here. Reward loyalty and avoid aggressive upselling.",
             "#0f2d1a", "#2ecc71"),
            ("⚠️", "Three-Plus Product Customers (>80% churn)",
             "Counter-intuitive but critical. These customers are overwhelmed or misaligned. Audit product fit and simplify their portfolio.",
             "#3d1515", "#e74c3c"),
        ]
        for icon, title, desc, bg, color in recs:
            st.markdown(
                f"""<div style='background:{bg}; border-left:4px solid {color};
                border-radius:10px; padding:14px 18px; margin-bottom:10px;'>
                <b style='color:{color}; font-size:14px;'>{icon} {title}</b><br>
                <span style='color:#d1d5db; font-size:13px;'>{desc}</span>
                </div>""", unsafe_allow_html=True
            )
