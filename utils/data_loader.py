"""
Data loading, KPI calculation, and engagement profiling utilities.
"""

import pandas as pd
import numpy as np
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "European_Bank.csv")


def load_raw_data() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH)


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # ── Engagement Profile Classification ─────────────────────────────────────
    def classify_engagement(row):
        active   = row["IsActiveMember"] == 1
        products = row["NumOfProducts"]
        balance  = row["Balance"]
        median_balance = 97000

        if active and products >= 2:
            return "Active Engaged"
        elif not active and balance > median_balance:
            return "Inactive High-Balance"
        elif active and products == 1:
            return "Active Low-Product"
        else:
            return "Inactive Disengaged"

    df["EngagementProfile"] = df.apply(classify_engagement, axis=1)

    # ── KPI Calculations ──────────────────────────────────────────────────────
    # 1. Relationship Strength Index (0-100)
    df["RelationshipStrengthIndex"] = (
        (df["IsActiveMember"]  * 30) +
        (df["NumOfProducts"].clip(1, 4) / 4 * 25) +
        (df["HasCrCard"]       * 15) +
        ((df["Tenure"] / 10)   * 20) +
        ((df["CreditScore"] - 350) / 500 * 10)
    ).round(2)

    # 2. Product Depth Index
    df["ProductDepthIndex"] = (df["NumOfProducts"] / 4 * 100).round(2)

    # 3. Balance-to-Salary Ratio
    df["BalanceSalaryRatio"] = (df["Balance"] / (df["EstimatedSalary"] + 1)).round(4)

    # 4. High-Value Disengaged flag
    median_bal = df["Balance"].median()
    median_sal = df["EstimatedSalary"].median()
    df["IsHighValueDisengaged"] = (
        (df["Balance"] > median_bal) &
        (df["EstimatedSalary"] > median_sal) &
        (df["IsActiveMember"] == 0)
    ).astype(int)

    # 5. Sticky Customer flag (very low churn risk profile)
    df["IsStickyCustomer"] = (
        (df["IsActiveMember"] == 1) &
        (df["NumOfProducts"] == 2) &
        (df["Tenure"] >= 5) &
        (df["HasCrCard"] == 1)
    ).astype(int)

    # 6. Age Group
    df["AgeGroup"] = pd.cut(
        df["Age"],
        bins=[17, 30, 40, 50, 60, 100],
        labels=["18-30", "31-40", "41-50", "51-60", "60+"]
    )

    # 7. Balance Tier
    df["BalanceTier"] = pd.cut(
        df["Balance"],
        bins=[-1, 0, 50_000, 100_000, 150_000, 300_000],
        labels=["Zero", "Low", "Medium", "High", "Very High"]
    )

    # 8. Salary Tier
    df["SalaryTier"] = pd.cut(
        df["EstimatedSalary"],
        bins=[0, 50_000, 100_000, 150_000, 200_000],
        labels=["Low", "Medium", "High", "Very High"]
    )

    # 9. Tenure Band
    df["TenureBand"] = pd.cut(
        df["Tenure"],
        bins=[-1, 2, 5, 7, 10],
        labels=["New (0-2)", "Growing (3-5)", "Established (6-7)", "Loyal (8-10)"]
    )

    # 10. Credit Card Stickiness Score
    df["CreditCardStickinessScore"] = (
        df["HasCrCard"] * (df["IsActiveMember"] * 60 + df["NumOfProducts"] * 20 + df["Tenure"] * 2)
    ).round(2)

    return df


def calculate_kpis(df: pd.DataFrame) -> dict:
    """Calculate all project KPIs."""
    active   = df[df["IsActiveMember"] == 1]
    inactive = df[df["IsActiveMember"] == 0]

    # Engagement Retention Ratio
    engagement_retention_ratio = round(
        (1 - active["Exited"].mean()) / (1 - inactive["Exited"].mean() + 0.001), 3
    )

    # Product Depth Index avg
    product_depth_index = round(df["ProductDepthIndex"].mean(), 2)

    # High-Balance Disengagement Rate
    high_bal = df[df["Balance"] > df["Balance"].median()]
    high_bal_disengagement = round(
        high_bal[high_bal["IsActiveMember"] == 0]["Exited"].mean() * 100, 2
    )

    # Credit Card Stickiness Score avg
    cc_stickiness = round(df["CreditCardStickinessScore"].mean(), 2)

    # Relationship Strength Index avg
    rsi_avg = round(df["RelationshipStrengthIndex"].mean(), 2)

    # High Value Disengaged count
    hvd_count = int(df["IsHighValueDisengaged"].sum())
    hvd_churn  = round(df[df["IsHighValueDisengaged"] == 1]["Exited"].mean() * 100, 2)

    # Sticky customer count & churn rate
    sticky_count = int(df["IsStickyCustomer"].sum())
    sticky_churn = round(df[df["IsStickyCustomer"] == 1]["Exited"].mean() * 100, 2)

    return {
        "total_customers":            len(df),
        "churn_rate":                 round(df["Exited"].mean() * 100, 2),
        "active_customers":           int(df["IsActiveMember"].sum()),
        "inactive_customers":         int((df["IsActiveMember"] == 0).sum()),
        "engagement_retention_ratio": engagement_retention_ratio,
        "product_depth_index":        product_depth_index,
        "high_bal_disengagement_rate":high_bal_disengagement,
        "cc_stickiness_score":        cc_stickiness,
        "relationship_strength_index":rsi_avg,
        "high_value_disengaged_count":hvd_count,
        "high_value_disengaged_churn":hvd_churn,
        "sticky_customer_count":      sticky_count,
        "sticky_customer_churn":      sticky_churn,
        "active_churn_rate":          round(active["Exited"].mean() * 100, 2),
        "inactive_churn_rate":        round(inactive["Exited"].mean() * 100, 2),
    }
