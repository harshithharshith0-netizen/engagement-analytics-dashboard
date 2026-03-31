"""
All chart functions for the Engagement Analytics Dashboard.
Dark-themed matplotlib/seaborn charts.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import numpy as np
import pandas as pd

# ── Global style ──────────────────────────────────────────────────────────────
BG      = "#0F1117"
CARD    = "#1A1F2E"
TEXT    = "#FFFFFF"
BLUE    = "#4F8BF9"
GREEN   = "#2ecc71"
RED     = "#e74c3c"
ORANGE  = "#f39c12"
PURPLE  = "#9b59b6"
TEAL    = "#1abc9c"
PINK    = "#e91e8c"
COLORS4 = [BLUE, GREEN, ORANGE, RED]
COLORS5 = [BLUE, GREEN, ORANGE, RED, PURPLE]

PROFILE_COLORS = {
    "Active Engaged":        GREEN,
    "Inactive High-Balance": ORANGE,
    "Active Low-Product":    BLUE,
    "Inactive Disengaged":   RED,
}


def _style(fig, axes=None):
    fig.patch.set_facecolor(BG)
    if axes is None:
        axes = fig.get_axes()
    for ax in axes:
        ax.set_facecolor(CARD)
        ax.tick_params(colors=TEXT, labelsize=9)
        ax.xaxis.label.set_color(TEXT)
        ax.yaxis.label.set_color(TEXT)
        ax.title.set_color(TEXT)
        for sp in ax.spines.values():
            sp.set_edgecolor("#2d3147")
    return fig


# ── HOME / OVERVIEW CHARTS ────────────────────────────────────────────────────

def engagement_profile_donut(df: pd.DataFrame) -> plt.Figure:
    counts = df["EngagementProfile"].value_counts()
    colors = [PROFILE_COLORS.get(k, BLUE) for k in counts.index]
    fig, ax = plt.subplots(figsize=(5, 4))
    wedges, texts, autos = ax.pie(
        counts.values, labels=counts.index, colors=colors,
        autopct="%1.1f%%", startangle=90,
        wedgeprops=dict(width=0.55, edgecolor=BG, linewidth=2),
        textprops=dict(color=TEXT, fontsize=9)
    )
    for at in autos: at.set_color(TEXT); at.set_fontsize(9)
    ax.set_title("Customer Engagement Profiles", color=TEXT, fontsize=12, fontweight="bold")
    return _style(fig)


def churn_by_engagement_profile(df: pd.DataFrame) -> plt.Figure:
    grp = df.groupby("EngagementProfile")["Exited"].mean().mul(100).sort_values(ascending=False)
    colors = [PROFILE_COLORS.get(k, BLUE) for k in grp.index]
    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(grp.index, grp.values, color=colors, edgecolor=BG, zorder=3)
    ax.set_ylabel("Churn Rate (%)"); ax.set_ylim(0, grp.max() * 1.3)
    ax.set_title("Churn Rate by Engagement Profile", color=TEXT, fontsize=12, fontweight="bold")
    ax.grid(axis="y", color="#2d3147", zorder=0)
    ax.tick_params(axis="x", rotation=15)
    for bar, val in zip(bars, grp.values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                f"{val:.1f}%", ha="center", color=TEXT, fontsize=10, fontweight="bold")
    return _style(fig)


def active_vs_inactive_comparison(df: pd.DataFrame) -> plt.Figure:
    active   = df[df["IsActiveMember"] == 1]["Exited"].mean() * 100
    inactive = df[df["IsActiveMember"] == 0]["Exited"].mean() * 100
    fig, ax = plt.subplots(figsize=(5, 4))
    bars = ax.bar(["Active Members", "Inactive Members"], [active, inactive],
                  color=[GREEN, RED], edgecolor=BG, width=0.5)
    ax.set_ylabel("Churn Rate (%)"); ax.set_ylim(0, 40)
    ax.set_title("Active vs Inactive Member Churn", color=TEXT, fontsize=12, fontweight="bold")
    ax.grid(axis="y", color="#2d3147", zorder=0)
    for bar, val in zip(bars, [active, inactive]):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                f"{val:.1f}%", ha="center", color=TEXT, fontsize=13, fontweight="bold")
    return _style(fig)


def rsi_distribution(df: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(df[df["Exited"]==0]["RelationshipStrengthIndex"], bins=30,
            alpha=0.7, color=GREEN, label="Retained", density=True)
    ax.hist(df[df["Exited"]==1]["RelationshipStrengthIndex"], bins=30,
            alpha=0.7, color=RED, label="Churned", density=True)
    ax.set_xlabel("Relationship Strength Index (0–100)")
    ax.set_ylabel("Density")
    ax.set_title("Relationship Strength Index Distribution by Churn Status",
                 color=TEXT, fontsize=12, fontweight="bold")
    ax.legend(facecolor=CARD, labelcolor=TEXT)
    return _style(fig)


# ── PRODUCT UTILIZATION CHARTS ────────────────────────────────────────────────

def churn_by_products(df: pd.DataFrame) -> plt.Figure:
    grp = df.groupby("NumOfProducts")["Exited"].mean().mul(100)
    fig, ax = plt.subplots(figsize=(6, 4))
    colors = [GREEN if v < 20 else ORANGE if v < 50 else RED for v in grp.values]
    bars = ax.bar(grp.index.astype(str), grp.values, color=colors, edgecolor=BG, zorder=3)
    ax.set_xlabel("Number of Products"); ax.set_ylabel("Churn Rate (%)")
    ax.set_title("Churn Rate by Number of Products", color=TEXT, fontsize=12, fontweight="bold")
    ax.grid(axis="y", color="#2d3147", zorder=0)
    for bar, val in zip(bars, grp.values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                f"{val:.1f}%", ha="center", color=TEXT, fontsize=12, fontweight="bold")
    return _style(fig)


def single_vs_multi_product(df: pd.DataFrame) -> plt.Figure:
    df2 = df.copy()
    df2["ProductType"] = df2["NumOfProducts"].apply(
        lambda x: "Single Product" if x == 1 else ("Optimal (2)" if x == 2 else "Over-Bundled (3+)")
    )
    grp = df2.groupby("ProductType")["Exited"].mean().mul(100)
    order = ["Single Product", "Optimal (2)", "Over-Bundled (3+)"]
    grp = grp.reindex([o for o in order if o in grp.index])
    colors = [ORANGE, GREEN, RED]
    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(grp.index, grp.values, color=colors[:len(grp)], edgecolor=BG)
    ax.set_ylabel("Churn Rate (%)")
    ax.set_title("Single vs Multi-Product Retention", color=TEXT, fontsize=12, fontweight="bold")
    ax.grid(axis="y", color="#2d3147")
    for bar, val in zip(bars, grp.values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                f"{val:.1f}%", ha="center", color=TEXT, fontsize=11, fontweight="bold")
    return _style(fig)


def product_depth_heatmap(df: pd.DataFrame) -> plt.Figure:
    pivot = df.groupby(["NumOfProducts", "IsActiveMember"])["Exited"].mean().mul(100).unstack()
    pivot.columns = ["Inactive", "Active"]
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.heatmap(pivot, annot=True, fmt=".1f", cmap="RdYlGn_r",
                ax=ax, linewidths=1, linecolor=BG,
                annot_kws={"size": 12, "color": TEXT},
                cbar_kws={"label": "Churn Rate (%)"})
    ax.set_title("Churn Rate % — Products × Activity Status",
                 color=TEXT, fontsize=12, fontweight="bold")
    ax.set_xlabel("Activity Status"); ax.set_ylabel("Number of Products")
    return _style(fig)


def product_count_distribution(df: pd.DataFrame) -> plt.Figure:
    all_prods = sorted(df["NumOfProducts"].unique())
    retained  = df[df["Exited"]==0]["NumOfProducts"].value_counts().reindex(all_prods, fill_value=0).sort_index()
    churned   = df[df["Exited"]==1]["NumOfProducts"].value_counts().reindex(all_prods, fill_value=0).sort_index()
    x = np.arange(len(all_prods))
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(x - 0.2, retained.values, 0.4, label="Retained", color=GREEN, edgecolor=BG)
    ax.bar(x + 0.2, churned.values,  0.4, label="Churned",  color=RED,   edgecolor=BG)
    ax.set_xticks(x); ax.set_xticklabels([f"{i} Products" for i in all_prods])
    ax.set_ylabel("Customer Count")
    ax.set_title("Product Count Distribution — Retained vs Churned",
                 color=TEXT, fontsize=12, fontweight="bold")
    ax.legend(facecolor=CARD, labelcolor=TEXT)
    ax.grid(axis="y", color="#2d3147")
    return _style(fig)


# ── FINANCIAL ANALYSIS CHARTS ─────────────────────────────────────────────────

def balance_activity_heatmap(df: pd.DataFrame) -> plt.Figure:
    pivot = df.groupby(["BalanceTier", "IsActiveMember"],
                       observed=True)["Exited"].mean().mul(100).unstack()
    pivot.columns = ["Inactive", "Active"]
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.heatmap(pivot, annot=True, fmt=".1f", cmap="RdYlGn_r",
                ax=ax, linewidths=1, linecolor=BG,
                annot_kws={"size": 11},
                cbar_kws={"label": "Churn Rate (%)"})
    ax.set_title("Churn Rate % — Balance Tier × Activity",
                 color=TEXT, fontsize=12, fontweight="bold")
    ax.set_xlabel("Activity Status"); ax.set_ylabel("Balance Tier")
    return _style(fig)


def salary_balance_scatter(df: pd.DataFrame, sample=800) -> plt.Figure:
    df_s = df.sample(min(sample, len(df)), random_state=42)
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = [RED if e == 1 else GREEN for e in df_s["Exited"]]
    ax.scatter(df_s["EstimatedSalary"]/1000, df_s["Balance"]/1000,
               c=colors, alpha=0.5, s=18, edgecolors="none")
    ax.set_xlabel("Estimated Salary (€k)"); ax.set_ylabel("Account Balance (€k)")
    ax.set_title("Salary vs Balance — Churn Mapping",
                 color=TEXT, fontsize=12, fontweight="bold")
    ax.grid(color="#2d3147", alpha=0.4)
    retained_patch = mpatches.Patch(color=GREEN, label="Retained")
    churned_patch  = mpatches.Patch(color=RED,   label="Churned")
    ax.legend(handles=[retained_patch, churned_patch], facecolor=CARD, labelcolor=TEXT)
    return _style(fig)


def high_value_disengaged_analysis(df: pd.DataFrame) -> plt.Figure:
    hvd     = df[df["IsHighValueDisengaged"] == 1]
    non_hvd = df[df["IsHighValueDisengaged"] == 0]
    categories = ["Churn Rate", "Avg Balance (€k)", "Avg Salary (€k)"]
    hvd_vals     = [hvd["Exited"].mean()*100,
                    hvd["Balance"].mean()/1000,
                    hvd["EstimatedSalary"].mean()/1000]
    non_vals     = [non_hvd["Exited"].mean()*100,
                    non_hvd["Balance"].mean()/1000,
                    non_hvd["EstimatedSalary"].mean()/1000]
    x = np.arange(len(categories)); w = 0.35
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(x - w/2, hvd_vals, w, label="High-Value Disengaged", color=ORANGE, edgecolor=BG)
    ax.bar(x + w/2, non_vals, w, label="Others",                color=BLUE,   edgecolor=BG)
    ax.set_xticks(x); ax.set_xticklabels(categories)
    ax.set_title("High-Value Disengaged vs Others",
                 color=TEXT, fontsize=12, fontweight="bold")
    ax.legend(facecolor=CARD, labelcolor=TEXT)
    ax.grid(axis="y", color="#2d3147")
    return _style(fig)


def premium_churn_by_balance_tier(df: pd.DataFrame) -> plt.Figure:
    grp = df.groupby("BalanceTier", observed=True)["Exited"].mean().mul(100)
    colors = [GREEN if v < 15 else ORANGE if v < 25 else RED for v in grp.values]
    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(grp.index.astype(str), grp.values, color=colors, edgecolor=BG, zorder=3)
    ax.set_ylabel("Churn Rate (%)"); ax.set_xlabel("Balance Tier")
    ax.set_title("Churn Rate by Balance Tier", color=TEXT, fontsize=12, fontweight="bold")
    ax.grid(axis="y", color="#2d3147", zorder=0)
    for bar, val in zip(bars, grp.values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                f"{val:.1f}%", ha="center", color=TEXT, fontsize=10, fontweight="bold")
    return _style(fig)


# ── RETENTION STRENGTH CHARTS ─────────────────────────────────────────────────

def sticky_vs_non_sticky(df: pd.DataFrame) -> plt.Figure:
    sticky     = df[df["IsStickyCustomer"] == 1]["Exited"].mean() * 100
    non_sticky = df[df["IsStickyCustomer"] == 0]["Exited"].mean() * 100
    fig, ax = plt.subplots(figsize=(5, 4))
    bars = ax.bar(["Sticky Customers", "Non-Sticky"], [sticky, non_sticky],
                  color=[GREEN, RED], edgecolor=BG, width=0.5)
    ax.set_ylabel("Churn Rate (%)"); ax.set_ylim(0, 35)
    ax.set_title("Sticky vs Non-Sticky Customer Churn", color=TEXT, fontsize=12, fontweight="bold")
    ax.grid(axis="y", color="#2d3147")
    for bar, val in zip(bars, [sticky, non_sticky]):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.4,
                f"{val:.1f}%", ha="center", color=TEXT, fontsize=13, fontweight="bold")
    return _style(fig)


def rsi_by_engagement_profile(df: pd.DataFrame) -> plt.Figure:
    grp = df.groupby("EngagementProfile")["RelationshipStrengthIndex"].mean().sort_values(ascending=True)
    colors = [PROFILE_COLORS.get(k, BLUE) for k in grp.index]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(grp.index, grp.values, color=colors, edgecolor=BG)
    ax.set_xlabel("Average Relationship Strength Index")
    ax.set_title("RSI by Engagement Profile", color=TEXT, fontsize=12, fontweight="bold")
    ax.grid(axis="x", color="#2d3147")
    for i, val in enumerate(grp.values):
        ax.text(val + 0.3, i, f"{val:.1f}", va="center", color=TEXT, fontsize=10)
    return _style(fig)


def churn_by_tenure_band(df: pd.DataFrame) -> plt.Figure:
    grp = df.groupby("TenureBand", observed=True)["Exited"].mean().mul(100)
    fig, ax = plt.subplots(figsize=(7, 4))
    colors = [GREEN if v < 18 else ORANGE if v < 22 else RED for v in grp.values]
    bars = ax.bar(grp.index.astype(str), grp.values, color=colors, edgecolor=BG, zorder=3)
    ax.set_ylabel("Churn Rate (%)"); ax.set_xlabel("Tenure Band")
    ax.set_title("Churn Rate by Tenure Band", color=TEXT, fontsize=12, fontweight="bold")
    ax.grid(axis="y", color="#2d3147", zorder=0)
    for bar, val in zip(bars, grp.values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                f"{val:.1f}%", ha="center", color=TEXT, fontsize=10, fontweight="bold")
    return _style(fig)


def engagement_threshold_line(df: pd.DataFrame) -> plt.Figure:
    rsi_bins = pd.cut(df["RelationshipStrengthIndex"], bins=10)
    grp = df.groupby(rsi_bins, observed=True)["Exited"].mean().mul(100)
    midpoints = [interval.mid for interval in grp.index]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(midpoints, grp.values, color=BLUE, lw=2.5, marker="o", ms=6, zorder=3)
    ax.fill_between(midpoints, grp.values, alpha=0.15, color=BLUE)
    ax.axhline(20, color=ORANGE, ls="--", lw=1.5, label="Overall churn rate (20.4%)")
    ax.set_xlabel("Relationship Strength Index")
    ax.set_ylabel("Churn Rate (%)")
    ax.set_title("Engagement Threshold vs Churn Rate",
                 color=TEXT, fontsize=12, fontweight="bold")
    ax.legend(facecolor=CARD, labelcolor=TEXT)
    ax.grid(color="#2d3147", zorder=0)
    return _style(fig)


def geography_engagement_heatmap(df: pd.DataFrame) -> plt.Figure:
    pivot = df.groupby(["Geography", "EngagementProfile"])["Exited"].mean().mul(100).unstack()
    fig, ax = plt.subplots(figsize=(9, 4))
    sns.heatmap(pivot, annot=True, fmt=".1f", cmap="RdYlGn_r",
                ax=ax, linewidths=1, linecolor=BG,
                annot_kws={"size": 10},
                cbar_kws={"label": "Churn Rate (%)"})
    ax.set_title("Churn Rate % — Geography × Engagement Profile",
                 color=TEXT, fontsize=12, fontweight="bold")
    ax.tick_params(axis="x", rotation=20)
    return _style(fig)


def kpi_gauge_bar(kpis: dict) -> plt.Figure:
    """Horizontal gauge bars for all 5 KPIs."""
    fig, axes = plt.subplots(5, 1, figsize=(8, 6))
    fig.patch.set_facecolor(BG)

    kpi_data = [
        ("Engagement Retention Ratio",  kpis["engagement_retention_ratio"],  2.0,  BLUE),
        ("Product Depth Index (avg %)",  kpis["product_depth_index"],         100,  GREEN),
        ("High-Balance Disengagement %", kpis["high_bal_disengagement_rate"], 50,   ORANGE),
        ("CC Stickiness Score (avg)",    kpis["cc_stickiness_score"],         100,  PURPLE),
        ("Relationship Strength Index",  kpis["relationship_strength_index"], 100,  TEAL),
    ]

    for ax, (label, value, max_val, color) in zip(axes, kpi_data):
        pct = min(value / max_val, 1.0)
        ax.barh([0], [pct], color=color, height=0.5)
        ax.barh([0], [1],   color="#2d3147", height=0.5, zorder=0)
        ax.set_xlim(0, 1); ax.set_ylim(-0.5, 0.5)
        ax.set_yticks([]); ax.set_xticks([])
        ax.set_facecolor(BG)
        ax.text(-0.01, 0, label, ha="right", va="center", color=TEXT, fontsize=9)
        ax.text(pct + 0.01, 0, f"{value}", ha="left", va="center",
                color=color, fontsize=10, fontweight="bold")
        for sp in ax.spines.values(): sp.set_visible(False)

    fig.suptitle("Key Performance Indicators", color=TEXT, fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    return fig
