# ============================================================
#  src/visualizations.py
#  Generates all 8 charts and saves to outputs/charts/
# ============================================================

import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.ticker import FuncFormatter
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import warnings
warnings.filterwarnings("ignore")

# ── Colour palette ────────────────────────────────────────────
DARK    = "#0d1117"
RED     = "#c8432b"
BLUE    = "#1a56a0"
GREEN   = "#1e7e5c"
AMBER   = "#b87800"
GRAY    = "#6b7280"
BG      = "#f5f4f0"
SURFACE = "#ffffff"
MUTED   = "#e5e3dc"
PALETTE = [RED, BLUE, GREEN, AMBER, GRAY,
           "#7c3aed", "#0891b2", "#b45309", "#be185d", "#0f766e"]

plt.rcParams.update({
    "figure.facecolor": BG,    "axes.facecolor": SURFACE,
    "axes.edgecolor":   MUTED, "axes.labelcolor": DARK,
    "axes.titlecolor":  DARK,  "xtick.color": GRAY,
    "ytick.color":      GRAY,  "text.color": DARK,
    "grid.color":       MUTED, "grid.linewidth": 0.6,
    "font.family":      "DejaVu Sans",
    "axes.spines.top":  False, "axes.spines.right": False,
})

OUTPUT_DIR = os.path.join("outputs", "charts")

comma = lambda x, _: f"{int(x):,}"
rupee = lambda x, _: f"₹{x:.0f}"


def _save(fig, name: str) -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"       saved → {path}")


def _title(ax, title: str, subtitle: str = "") -> None:
    ax.set_title(title, fontsize=13, fontweight="bold", pad=10, color=DARK)
    if subtitle:
        ax.text(0.5, 1.025, subtitle, transform=ax.transAxes,
                fontsize=9, color=GRAY, ha="center")


# ── Chart 1: Top 10 Busiest Stations ─────────────────────────
def chart_busiest_stations(df: pd.DataFrame) -> None:
    top = df["From_Station"].value_counts().head(10).sort_values()
    fig, ax = plt.subplots(figsize=(11, 6), facecolor=BG)
    bar_c = [RED if i == len(top) - 1 else BLUE for i in range(len(top))]
    bars = ax.barh(top.index, top.values, color=bar_c, height=0.65, edgecolor="none")
    for bar, val in zip(bars, top.values):
        ax.text(val + 120, bar.get_y() + bar.get_height() / 2,
                f"{val:,}", va="center", fontsize=9, color=DARK)
    ax.set_xlabel("Number of Trips", fontsize=10, color=GRAY)
    ax.xaxis.set_major_formatter(FuncFormatter(comma))
    ax.set_xlim(0, top.max() * 1.15)
    ax.axvline(top.mean(), color=AMBER, linewidth=1.2, linestyle="--", alpha=0.7)
    ax.text(top.mean() + 50, 0.3, "avg", color=AMBER, fontsize=8)
    _title(ax, "Top 10 Busiest Origin Stations",
           "Rajiv Chowk dominates — 3× more trips than the next tier")
    plt.tight_layout(pad=2)
    _save(fig, "fig1_busiest_stations.png")


# ── Chart 2: Monthly Trip Trend ───────────────────────────────
def chart_monthly_trend(df: pd.DataFrame) -> None:
    monthly = df.groupby(["Year", "Month"])["TripID"].count().reset_index()
    month_labels = ["Jan","Feb","Mar","Apr","May","Jun",
                    "Jul","Aug","Sep","Oct","Nov","Dec"]
    colors_yr = {2022: RED, 2023: BLUE, 2024: GREEN}
    fig, ax = plt.subplots(figsize=(12, 5), facecolor=BG)
    for yr in sorted(df["Year"].unique()):
        sub = monthly[monthly["Year"] == yr].sort_values("Month")
        ax.plot(sub["Month"], sub["TripID"], marker="o", markersize=5,
                color=colors_yr.get(yr, GRAY), linewidth=2, label=str(yr))
        ax.fill_between(sub["Month"], sub["TripID"],
                        alpha=0.07, color=colors_yr.get(yr, GRAY))
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(month_labels, fontsize=9)
    ax.yaxis.set_major_formatter(FuncFormatter(comma))
    ax.set_ylabel("Number of Trips", fontsize=10, color=GRAY)
    ax.grid(axis="y", alpha=0.5)
    ax.legend(title="Year", fontsize=9, title_fontsize=9)
    _title(ax, "Monthly Trip Volume — 2022 to 2024",
           "Consistent ridership; Feb dips and Jul–Aug peaks each year")
    plt.tight_layout(pad=2)
    _save(fig, "fig2_monthly_trend.png")


# ── Chart 3: Ticket Type Pie ──────────────────────────────────
def chart_ticket_type(df: pd.DataFrame) -> None:
    tt = df["Ticket_Type"].value_counts()
    colors_tt = [RED, BLUE, GREEN, AMBER, GRAY]
    fig, ax = plt.subplots(figsize=(8, 6), facecolor=BG)
    _, _, autotexts = ax.pie(
        tt.values, labels=None, autopct="%1.1f%%",
        colors=colors_tt[:len(tt)], explode=[0.04] * len(tt),
        startangle=140, pctdistance=0.75,
        wedgeprops={"edgecolor": "white", "linewidth": 2},
    )
    for at in autotexts:
        at.set_fontsize(10); at.set_color("white"); at.set_fontweight("bold")
    patches = [
        mpatches.Patch(color=colors_tt[i],
                       label=f"{tt.index[i]}  ({tt.values[i]:,})")
        for i in range(len(tt))
    ]
    ax.legend(handles=patches, loc="lower center",
              bbox_to_anchor=(0.5, -0.08), fontsize=10,
              frameon=False, ncol=2)
    _title(ax, "Ticket Type Distribution",
           "Tourist Card accounts for nearly 40% of all trips")
    plt.tight_layout(pad=2)
    _save(fig, "fig3_ticket_type.png")


# ── Chart 4: Dual Heatmaps ────────────────────────────────────
def chart_heatmaps(df: pd.DataFrame) -> None:
    month_order = ["Jan","Feb","Mar","Apr","May","Jun",
                   "Jul","Aug","Sep","Oct","Nov","Dec"]
    pivot = (df.pivot_table(index="MonthName", columns="Year",
                             values="TripID", aggfunc="count")
               .reindex(month_order))
    rem_pivot = df.pivot_table(index="Remarks", columns="Year",
                                values="TripID", aggfunc="count")
    fig, axes = plt.subplots(1, 2, figsize=(14, 6), facecolor=BG)
    sns.heatmap(pivot, ax=axes[0], annot=True, fmt=".0f", cmap="YlOrRd",
                linewidths=0.5, linecolor=BG,
                annot_kws={"size": 9}, cbar_kws={"shrink": 0.7})
    axes[0].set_title("Trips by Month & Year", fontsize=13,
                      fontweight="bold", pad=10)
    axes[0].set_xlabel("Year"); axes[0].set_ylabel("")
    sns.heatmap(rem_pivot, ax=axes[1], annot=True, fmt=".0f", cmap="Blues",
                linewidths=0.5, linecolor=BG,
                annot_kws={"size": 9}, cbar_kws={"shrink": 0.7})
    axes[1].set_title("Trip Conditions (Remarks) by Year", fontsize=13,
                      fontweight="bold", pad=10)
    axes[1].set_xlabel("Year"); axes[1].set_ylabel("")
    plt.tight_layout(pad=2)
    _save(fig, "fig4_heatmaps.png")


# ── Chart 5: Distance Band + Fare Distribution ────────────────
def chart_distance_fare(df: pd.DataFrame) -> None:
    dist_counts = df["dist_band"].value_counts().sort_index()
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), facecolor=BG)
    bars = axes[0].bar(dist_counts.index, dist_counts.values,
                       color=PALETTE[:5], edgecolor="none", width=0.6)
    for bar, val in zip(bars, dist_counts.values):
        axes[0].text(bar.get_x() + bar.get_width() / 2, val + 400,
                     f"{val:,}", ha="center", fontsize=9, color=DARK)
    axes[0].set_ylabel("Number of Trips", fontsize=10, color=GRAY)
    axes[0].yaxis.set_major_formatter(FuncFormatter(comma))
    axes[0].set_xlabel("Distance Band", fontsize=10, color=GRAY)
    _title(axes[0], "Trip Distribution by Distance",
           "2–5 km is the most common trip length")

    axes[1].hist(df["Fare"], bins=40, color=BLUE,
                 edgecolor="white", linewidth=0.5, alpha=0.9)
    axes[1].axvline(df["Fare"].mean(), color=RED, linewidth=1.8,
                    linestyle="--", label=f"Mean ₹{df['Fare'].mean():.0f}")
    axes[1].axvline(df["Fare"].median(), color=AMBER, linewidth=1.8,
                    linestyle="--", label=f"Median ₹{df['Fare'].median():.0f}")
    axes[1].set_xlabel("Fare (₹)", fontsize=10, color=GRAY)
    axes[1].set_ylabel("Frequency", fontsize=10, color=GRAY)
    axes[1].yaxis.set_major_formatter(FuncFormatter(comma))
    axes[1].legend(fontsize=9)
    _title(axes[1], "Fare Distribution", "Roughly uniform spread ₹10–₹200")
    plt.tight_layout(pad=2)
    _save(fig, "fig5_distance_fare.png")


# ── Chart 6: Top 10 Routes ────────────────────────────────────
def chart_top_routes(df: pd.DataFrame) -> None:
    top = df["Route"].value_counts().head(10).sort_values()
    fig, ax = plt.subplots(figsize=(12, 6), facecolor=BG)
    colors_r = [RED if i == len(top) - 1 else BLUE for i in range(len(top))]
    bars = ax.barh(top.index, top.values,
                   color=colors_r, height=0.6, edgecolor="none")
    for bar, val in zip(bars, top.values):
        ax.text(val + 5, bar.get_y() + bar.get_height() / 2,
                f"{val:,}", va="center", fontsize=9, color=DARK)
    ax.set_xlabel("Number of Trips", fontsize=10, color=GRAY)
    ax.xaxis.set_major_formatter(FuncFormatter(comma))
    ax.set_xlim(0, top.max() * 1.15)
    ax.tick_params(axis="y", labelsize=9)
    _title(ax, "Top 10 Routes by Trip Count",
           "All top routes originate from Rajiv Chowk — critical interchange hub")
    plt.tight_layout(pad=2)
    _save(fig, "fig6_top_routes.png")


# ── Chart 7: Station Clustering ───────────────────────────────
def chart_clustering(df: pd.DataFrame) -> None:
    sdf = df.groupby("From_Station").agg(
        trips=("TripID", "count"),
        avg_fare=("Fare", "mean"),
        avg_dist=("Distance_km", "mean"),
        avg_pass=("Passengers", "mean"),
    ).reset_index()
    X = StandardScaler().fit_transform(
        sdf[["trips", "avg_fare", "avg_dist", "avg_pass"]].fillna(0))
    sdf["cluster"] = KMeans(n_clusters=3, random_state=42, n_init=10).fit_predict(X)
    clabel  = {0: "Medium Demand", 1: "Low Demand", 2: "High Demand"}
    ccolors = {0: AMBER, 1: BLUE, 2: RED}

    fig, ax = plt.subplots(figsize=(11, 7), facecolor=BG)
    for c, label in clabel.items():
        sub = sdf[sdf["cluster"] == c]
        ax.scatter(sub["trips"], sub["avg_fare"],
                   c=ccolors[c], alpha=0.7, s=60,
                   label=f"{label} ({len(sub)} stations)",
                   edgecolors="white", linewidth=0.4)
    for _, row in sdf.nlargest(6, "trips").iterrows():
        ax.annotate(row["From_Station"],
                    (row["trips"], row["avg_fare"]),
                    xytext=(6, 4), textcoords="offset points",
                    fontsize=8, color=DARK)
    ax.set_xlabel("Number of Trips (Origin)", fontsize=10, color=GRAY)
    ax.set_ylabel("Average Fare (₹)", fontsize=10, color=GRAY)
    ax.xaxis.set_major_formatter(FuncFormatter(comma))
    ax.yaxis.set_major_formatter(FuncFormatter(rupee))
    ax.legend(fontsize=9)
    _title(ax, "Station Clustering by Demand (K-Means, k=3)",
           "3 clear demand tiers: High (hub), Medium, Low")
    plt.tight_layout(pad=2)
    _save(fig, "fig7_clustering.png")


# ── Chart 8: Year-on-Year Comparison ─────────────────────────
def chart_yearly_comparison(df: pd.DataFrame) -> None:
    ydf = df.groupby("Year").agg(
        trips=("TripID", "count"),
        total_pass=("Passengers", "sum"),
        avg_fare=("Fare", "mean"),
    ).reset_index()
    fig, axes = plt.subplots(1, 3, figsize=(14, 5), facecolor=BG)
    bc = [RED, BLUE, GREEN]
    ys = ydf["Year"].astype(str)

    axes[0].bar(ys, ydf["trips"], color=bc, width=0.5, edgecolor="none")
    for i, v in enumerate(ydf["trips"]):
        axes[0].text(i, v * 1.01, f"{v:,}", ha="center",
                     fontsize=10, fontweight="bold", color=DARK)
    axes[0].set_ylim(0, ydf["trips"].max() * 1.12)
    _title(axes[0], "Total Trips per Year")

    axes[1].bar(ys, ydf["total_pass"] / 1e6, color=bc, width=0.5, edgecolor="none")
    for i, v in enumerate(ydf["total_pass"]):
        axes[1].text(i, v / 1e6 * 1.01, f"{v/1e6:.2f}M", ha="center",
                     fontsize=10, fontweight="bold", color=DARK)
    axes[1].set_ylim(0, ydf["total_pass"].max() / 1e6 * 1.12)
    _title(axes[1], "Total Passengers per Year")

    axes[2].bar(ys, ydf["avg_fare"], color=bc, width=0.5, edgecolor="none")
    for i, v in enumerate(ydf["avg_fare"]):
        axes[2].text(i, v * 1.01, f"₹{v:.2f}", ha="center",
                     fontsize=10, fontweight="bold", color=DARK)
    axes[2].set_ylim(0, ydf["avg_fare"].max() * 1.12)
    _title(axes[2], "Average Fare per Year (₹)")
    plt.tight_layout(pad=2)
    _save(fig, "fig8_yearly_comparison.png")


# ── Master runner ─────────────────────────────────────────────
def generate_all_charts(df: pd.DataFrame) -> None:
    chart_busiest_stations(df)
    chart_monthly_trend(df)
    chart_ticket_type(df)
    chart_heatmaps(df)
    chart_distance_fare(df)
    chart_top_routes(df)
    chart_clustering(df)
    chart_yearly_comparison(df)
