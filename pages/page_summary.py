"""Project Summary & Recommendations Page."""
import streamlit as st
import pandas as pd


def render(df: pd.DataFrame, kpis: dict):
    st.markdown("# 📖 Project Summary & Recommendations")
    st.markdown("---")

    tab1, tab2, tab3 = st.tabs(["🎯 Objectives & Methodology", "📊 Key Findings", "💼 Recommendations"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### Primary Objectives")
            for item in [
                "Evaluate the relationship between engagement and churn",
                "Measure retention impact of product count and product mix",
                "Identify disengaged yet high-value customers",
                "Define sticky customer profiles",
                "Measure churn stability across engagement tiers",
            ]:
                st.markdown(f"✅ {item}")

        with col2:
            st.markdown("### Secondary Objectives")
            for item in [
                "Support engagement-driven retention strategies",
                "Improve product bundling decisions",
                "Reduce silent churn among premium customers",
                "Identify engagement thresholds linked to retention",
                "Enable interactive customer filtering & detection",
            ]:
                st.markdown(f"🔵 {item}")

        st.markdown("---")
        st.markdown("### Analytical Methodology")
        steps = {
            "Step": ["1", "2", "3", "4", "5", "6"],
            "Phase": [
                "Data Ingestion & Validation",
                "Engagement Classification",
                "Product Utilization Analysis",
                "Financial vs Engagement Analysis",
                "Retention Strength Assessment",
                "KPI Computation",
            ],
            "What was done": [
                "Loaded 10,000 customer records, validated all fields, confirmed binary variable consistency",
                "Classified customers into 4 profiles: Active Engaged, Inactive High-Balance, Active Low-Product, Inactive Disengaged",
                "Analyzed churn by product count, single vs multi-product, product-activity interaction",
                "Cross-analyzed balance tiers vs activity, identified high-value disengaged segment, salary-balance mismatch",
                "Defined sticky customer profiles, measured RSI distribution, analyzed tenure bands",
                "Computed 5 KPIs: Engagement Retention Ratio, Product Depth Index, High-Balance Disengagement Rate, CC Stickiness Score, RSI",
            ]
        }
        st.dataframe(pd.DataFrame(steps), use_container_width=True)

        st.markdown("---")
        st.markdown("### KPI Definitions")
        kpi_def = {
            "KPI Name": [
                "Engagement Retention Ratio",
                "Product Depth Index",
                "High-Balance Disengagement Rate",
                "Credit Card Stickiness Score",
                "Relationship Strength Index",
            ],
            "Formula": [
                "(1 - active_churn) / (1 - inactive_churn)",
                "NumOfProducts / 4 × 100",
                "Churn rate of inactive high-balance customers",
                "HasCrCard × (Active×60 + Products×20 + Tenure×2)",
                "Active×30 + Products/4×25 + CrCard×15 + Tenure/10×20 + CreditScore×10",
            ],
            "Value": [
                f"{kpis['engagement_retention_ratio']}x",
                f"{kpis['product_depth_index']}%",
                f"{kpis['high_bal_disengagement_rate']}%",
                f"{kpis['cc_stickiness_score']}",
                f"{kpis['relationship_strength_index']}/100",
            ],
            "Interpretation": [
                "Active members retain this many times better than inactive",
                "Average utilization of the product portfolio",
                "Risk of premium churn among high-balance inactive customers",
                "Strength of credit card ownership as a loyalty driver",
                "Overall strength of customer-bank relationship",
            ]
        }
        st.dataframe(pd.DataFrame(kpi_def), use_container_width=True)

    with tab2:
        st.markdown("### 📊 Key Findings Summary")
        findings = [
            ("⚡", "Engagement is the #1 Retention Driver",
             f"Active members churn at {kpis['active_churn_rate']}% vs {kpis['inactive_churn_rate']}% for inactive members — a {round(kpis['inactive_churn_rate']/kpis['active_churn_rate'],1)}x difference. Engagement matters more than balance or salary.",
             "#1e3a5f", "#4F8BF9"),
            ("📦", "The Product Paradox",
             "Customers with 2 products churn at just 7.6% — the lowest of all groups. But customers with 3-4 products churn at over 80-100%. More is not better — fit is what matters.",
             "#0f2d1a", "#2ecc71"),
            ("💎", "Silent Premium Churn Risk",
             f"{kpis['high_value_disengaged_count']} customers have high balance AND high salary but are inactive. These 'at-risk premium' customers churn at {kpis['high_value_disengaged_churn']}% — a massive revenue risk.",
             "#3d2e10", "#f39c12"),
            ("🔒", "Sticky Customer Formula",
             f"Customers who are active + 2 products + 5+ years tenure + credit card churn at just {kpis['sticky_customer_churn']}% vs the overall {kpis['churn_rate']}%. This defines the ideal retention profile.",
             "#1a1530", "#9b59b6"),
            ("📈", "RSI Threshold",
             "Customers with Relationship Strength Index above 55 show significantly lower churn. Moving customers from RSI below 40 to above 55 is the key engagement target.",
             "#0f1f2d", "#1abc9c"),
            ("🌍", "Geography × Engagement Interaction",
             "Germany's high churn (32.4%) is concentrated in the Inactive Disengaged and Inactive High-Balance profiles. It is an engagement problem, not purely a location problem.",
             "#3d1515", "#e74c3c"),
        ]
        for icon, title, desc, bg, color in findings:
            st.markdown(
                f"""<div style='background:{bg}; border-left:4px solid {color};
                border-radius:10px; padding:14px 18px; margin-bottom:12px;'>
                <b style='color:{color}; font-size:15px;'>{icon} {title}</b><br>
                <span style='color:#d1d5db; font-size:13px; line-height:1.7;'>{desc}</span>
                </div>""", unsafe_allow_html=True
            )

    with tab3:
        st.markdown("### 💼 Strategic Recommendations")
        recs = [
            ("🔴 URGENT", "Re-engage Inactive High-Balance Customers",
             f"Launch a dedicated 'Silent Premium' re-engagement campaign targeting the {kpis['high_value_disengaged_count']} high-value disengaged customers. Assign personal relationship managers. Offer exclusive loyalty benefits within 30 days.",
             "#3d1515", "#e74c3c"),
            ("🟠 HIGH", "Fix the 3+ Product Problem",
             "Audit all customers with 3-4 products. Conduct a product-fit review and simplify their portfolio. Over-bundling is driving extreme churn — this is a cross-sell strategy failure.",
             "#3d2e10", "#f39c12"),
            ("🟡 MEDIUM", "Convert Active Low-Product Customers",
             "The 'Active Low-Product' segment is a growth opportunity. They are engaged but under-served. Proactively offer a second product within 90 days — this moves them into the optimal 2-product zone.",
             "#2d2a10", "#f1c40f"),
            ("🟢 STANDARD", "Protect and Reward Sticky Customers",
             f"The {kpis['sticky_customer_count']} sticky customers are your most loyal base. Invest in keeping them: loyalty rewards, milestone recognition, early access to new products.",
             "#0f2d1a", "#2ecc71"),
            ("🔵 STRATEGIC", "Build RSI-Based Intervention System",
             "Implement an automated RSI scoring system in your CRM. Any customer whose RSI drops below 40 triggers an engagement alert. Target: move 20% of below-40 RSI customers above 55 within 12 months.",
             "#1e3a5f", "#4F8BF9"),
            ("🟣 LONG-TERM", "Germany Market Strategy",
             "Germany's churn problem is an engagement problem. Launch a dedicated Germany engagement programme focused on activity re-activation, local product design, and in-branch digital support.",
             "#1a1530", "#9b59b6"),
        ]
        for priority, title, desc, bg, color in recs:
            st.markdown(
                f"""<div style='background:{bg}; border-left:4px solid {color};
                border-radius:10px; padding:16px 18px; margin-bottom:12px;'>
                <span style='color:{color}; font-size:12px; font-weight:700;'>{priority}</span><br>
                <b style='color:#FFFFFF; font-size:15px;'>{title}</b><br>
                <span style='color:#d1d5db; font-size:13px; line-height:1.7;'>{desc}</span>
                </div>""", unsafe_allow_html=True
            )

        st.markdown("---")
        st.markdown("### 📋 Conclusion")
        st.markdown("""
        <div style='background:#1A1F2E; border-radius:12px; padding:20px 24px; font-size:14px; color:#d1d5db; line-height:1.8;'>
        This project reframes customer churn from a <b style='color:#4F8BF9;'>behavioral and relationship-strength perspective</b>.
        By focusing on engagement and product utilization rather than demographics alone,
        it provides actionable insights for <b style='color:#2ecc71;'>retention strategy design</b>,
        <b style='color:#f39c12;'>product optimization</b>, and <b style='color:#9b59b6;'>customer loyalty enhancement</b>.<br><br>
        The analysis demonstrates that <b style='color:#FFFFFF;'>engagement is a stronger predictor of churn than financial metrics</b>.
        A customer with a high balance but low engagement is far more likely to churn than an active customer
        with a modest balance. Banks that design retention strategies around behavioral signals —
        activity status, product fit, relationship depth — will outperform those that rely on
        financial profiling alone.
        </div>
        """, unsafe_allow_html=True)
