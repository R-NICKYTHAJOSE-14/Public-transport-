# ============================================================
#  src/data_loader.py
#  Loads delhi_metro_updated.csv, cleans it, returns clean df
# ============================================================

import pandas as pd
import os


def load_and_clean(csv_path: str) -> pd.DataFrame:
    """
    Load the Delhi Metro CSV, fix types, fill missing values,
    normalize station names, and derive helper columns.
    Returns a clean, fully-typed DataFrame.
    """

    if not os.path.exists(csv_path):
        raise FileNotFoundError(
            f"\n[ERROR] '{csv_path}' not found.\n"
            "Place delhi_metro_updated.csv in the project root folder."
        )

    df = pd.read_csv(csv_path)

    # ── 1. Parse date ────────────────────────────────────────
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors='coerce')
        df["Year"] = df["Date"].dt.year

    # ── 2. Normalize station names ───────────────────────────
    df["From_Station"] = df["From_Station"].str.strip().str.title()
    df["To_Station"]   = df["To_Station"].str.strip().str.title()

    # ── 3. Fill missing values ───────────────────────────────
    df["Ticket_Type"] = df["Ticket_Type"].fillna("Unknown")
    df["Passengers"]  = df["Passengers"].fillna(df["Passengers"].median())
    df["Remarks"]     = df["Remarks"].fillna("Unspecified")

    # ── 4. Derive helper columns ─────────────────────────────
    df["TripID"]    = range(1, len(df) + 1)
    df["Fare"]      = 10 + (df["Distance_km"] * 1.5)  # Delhi Metro fare: ₹10 base + ₹1.5 per km
    df["Year"]      = df["Date"].dt.year
    df["Month"]     = df["Date"].dt.month
    df["MonthName"] = df["Date"].dt.strftime("%b")
    df["Quarter"]   = df["Date"].dt.quarter
    df["DayOfWeek"] = df["Date"].dt.day_name()
    df["Route"]     = df["From_Station"] + " → " + df["To_Station"]
    df["dist_band"] = pd.cut(
        df["Distance_km"],
        bins=[0, 2, 5, 10, 20, 100],
        labels=["<2 km", "2-5 km", "5-10 km", "10-20 km", ">20 km"],
    )

    return df


def data_summary(df: pd.DataFrame) -> None:
    """Print a quick data quality summary."""
    print(f"  Shape          : {df.shape[0]:,} rows × {df.shape[1]} columns")
    print(f"  Date range     : {df['Date'].min().date()} → {df['Date'].max().date()}")
    print(f"  Stations (from): {df['From_Station'].nunique():,} unique")
    print(f"  Stations (to)  : {df['To_Station'].nunique()} unique")
    print(f"  Missing values : {df.isnull().sum().sum()} remaining after cleaning")
    print(f"  Duplicates     : {df.duplicated().sum()}")
