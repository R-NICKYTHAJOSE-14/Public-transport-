# ============================================================
#  src/clustering.py
#  K-Means station clustering — attaches cluster labels to df
# ============================================================

import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import warnings
warnings.filterwarnings("ignore")

CLUSTER_NAMES = {0: "Medium Demand", 1: "Low Demand", 2: "High Demand"}


def run_clustering(df: pd.DataFrame, n_clusters: int = 3) -> pd.DataFrame:
    """
    Clusters From_Station by trip volume, fare, distance, passengers.
    Adds 'station_cluster' and 'station_cluster_label' columns to df.
    Returns the updated DataFrame.
    """

    # Build per-station feature matrix
    sdf = df.groupby("From_Station").agg(
        trips    = ("TripID",       "count"),
        avg_fare = ("Fare",         "mean"),
        avg_dist = ("Distance_km",  "mean"),
        avg_pass = ("Passengers",   "mean"),
    ).reset_index()

    features = sdf[["trips", "avg_fare", "avg_dist", "avg_pass"]].fillna(0)
    X = StandardScaler().fit_transform(features)

    sdf["cluster"] = KMeans(
        n_clusters=n_clusters, random_state=42, n_init=10
    ).fit_predict(X)

    # Re-label clusters so "High Demand" always has the most trips
    cluster_avg_trips = sdf.groupby("cluster")["trips"].mean()
    sorted_clusters   = cluster_avg_trips.sort_values(ascending=False).index.tolist()
    remap = {sorted_clusters[0]: 2,   # High
             sorted_clusters[1]: 0,   # Medium
             sorted_clusters[2]: 1}   # Low
    sdf["cluster"] = sdf["cluster"].map(remap)
    sdf["cluster_label"] = sdf["cluster"].map(CLUSTER_NAMES)

    # Merge back into main df
    cluster_map = sdf.set_index("From_Station")["cluster_label"].to_dict()
    df["station_cluster"] = df["From_Station"].map(cluster_map)

    # Print cluster summary
    summary = sdf.groupby("cluster_label").agg(
        Stations   = ("From_Station", "count"),
        Avg_Trips  = ("trips",        "mean"),
        Avg_Fare   = ("avg_fare",     "mean"),
    ).round(1)
    print("\n  Station Cluster Summary:")
    print(summary.to_string())

    return df


def get_cluster_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Returns a per-station DataFrame with cluster assignments."""
    sdf = df.groupby("From_Station").agg(
        trips       = ("TripID",       "count"),
        avg_fare    = ("Fare",         "mean"),
        avg_dist    = ("Distance_km",  "mean"),
        avg_pass    = ("Passengers",   "mean"),
        cluster_lbl = ("station_cluster", "first"),
    ).reset_index()
    return sdf.sort_values("trips", ascending=False)
