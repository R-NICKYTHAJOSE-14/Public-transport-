# ============================================================
#  src/eda.py
#  Exploratory Data Analysis — returns a results dict used
#  by visualizations and the report generator.
# ============================================================

import pandas as pd


def run_eda(df: pd.DataFrame) -> dict:
    """
    Runs full EDA on the cleaned DataFrame.
    Returns a dictionary of all computed results.
    """

    results = {}

    # ── Yearly summary ────────────────────────────────────────
    results["yearly"] = df.groupby("Year").agg(
        Trips=("TripID", "count"),
        Total_Passengers=("Passengers", "sum"),
        Avg_Fare=("Fare", "mean"),
        Avg_Distance_km=("Distance_km", "mean"),
    ).round(2)

    # ── Monthly trip counts ───────────────────────────────────
    results["monthly_trips"] = (
        df.groupby(["Year", "Month"])["TripID"].count().reset_index(name="Trips")
    )

    # ── Top / bottom stations ─────────────────────────────────
    station_counts = df["From_Station"].value_counts()
    results["top10_stations"]    = station_counts.head(10)
    results["bottom10_stations"] = station_counts.tail(10)
    results["all_station_counts"] = station_counts

    # ── Top routes ────────────────────────────────────────────
    results["top10_routes"] = df["Route"].value_counts().head(10)

    # ── Ticket type breakdown ─────────────────────────────────
    results["ticket_type"] = df["Ticket_Type"].value_counts()

    # ── Remarks (travel condition) breakdown ──────────────────
    results["remarks_stats"] = df.groupby("Remarks").agg(
        Trips=("TripID", "count"),
        Avg_Passengers=("Passengers", "mean"),
        Avg_Fare=("Fare", "mean"),
    ).round(2)

    # ── Distance band distribution ────────────────────────────
    results["dist_band"] = df["dist_band"].value_counts().sort_index()

    # ── Fare statistics ───────────────────────────────────────
    results["fare_mean"]   = df["Fare"].mean()
    results["fare_median"] = df["Fare"].median()
    results["fare_std"]    = df["Fare"].std()
    results["fare_series"] = df["Fare"]

    # ── Anomalies ─────────────────────────────────────────────
    results["anomaly_long_dist"]  = int((df["Distance_km"] > 40).sum())
    results["anomaly_high_fare"]  = int((df["Fare"] > 190).sum())
    results["anomaly_low_pass"]   = int((df["Passengers"] < 5).sum())

    # ── Pivot tables for heatmaps ─────────────────────────────
    month_order = ["Jan","Feb","Mar","Apr","May","Jun",
                   "Jul","Aug","Sep","Oct","Nov","Dec"]
    results["heatmap_month_year"] = (
        df.pivot_table(index="MonthName", columns="Year",
                       values="TripID", aggfunc="count")
          .reindex(month_order)
    )
    results["heatmap_remarks_year"] = df.pivot_table(
        index="Remarks", columns="Year", values="TripID", aggfunc="count"
    )

    # ── Peak vs off-peak ──────────────────────────────────────
    peak_mask = df["Remarks"].str.lower().str.contains("peak", na=False)
    results["peak_vs_offpeak"] = df.groupby(peak_mask).agg(
        Trips=("TripID", "count"),
        Avg_Passengers=("Passengers", "mean"),
        Avg_Fare=("Fare", "mean"),
        Avg_Distance=("Distance_km", "mean"),
    ).round(2)
    results["peak_vs_offpeak"].index = ["Off-Peak / Other", "Peak"]

    return results


def print_eda_summary(results: dict) -> None:
    """Pretty-print EDA results to console."""
    print("\n  ── Yearly Overview ──")
    print(results["yearly"].to_string())

    print("\n  ── Top 10 Busiest Stations ──")
    print(results["top10_stations"].to_string())

    print("\n  ── Top 10 Routes ──")
    print(results["top10_routes"].to_string())

    print("\n  ── Ticket Type Breakdown ──")
    print(results["ticket_type"].to_string())

    print("\n  ── Distance Band Distribution ──")
    print(results["dist_band"].to_string())

    print(f"\n  ── Anomalies ──")
    print(f"  Trips > 40 km    : {results['anomaly_long_dist']:,}")
    print(f"  Fare  > ₹190     : {results['anomaly_high_fare']:,}")
    print(f"  Passengers < 5   : {results['anomaly_low_pass']:,}")
