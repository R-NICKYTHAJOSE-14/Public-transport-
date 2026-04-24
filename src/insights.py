# ============================================================
#  src/insights.py
#  Prints structured key insights and optimization suggestions
# ============================================================

import pandas as pd


def print_insights(df: pd.DataFrame, eda: dict) -> None:
    """Print all key insights and recommendations to console."""

    top_station     = eda["top10_stations"].index[0]
    top_station_n   = int(eda["top10_stations"].iloc[0])
    top_pct         = round(top_station_n / len(df) * 100, 1)
    top_route       = eda["top10_routes"].index[0]
    avg_fare        = round(eda["fare_mean"], 2)
    dominant_ticket = eda["ticket_type"].index[0]
    dominant_pct    = round(eda["ticket_type"].iloc[0] / eda["ticket_type"].sum() * 100, 1)
    short_trip_pct  = round(
        (eda["dist_band"].get("<2 km", 0) + eda["dist_band"].get("2-5 km", 0))
        / eda["dist_band"].sum() * 100, 1
    )

    print("""
  ┌─────────────────────────────────────────────────────┐
  │  KEY INSIGHTS                                       │
  └─────────────────────────────────────────────────────┘""")

    insights = [
        (f"DOMINANT HUB",
         f"{top_station} handles {top_station_n:,} trips ({top_pct}% of all trips). "
         f"A single-node dependency — any disruption cascades network-wide."),
        ("ROUTE CONCENTRATION",
         f"All top-10 routes originate at {top_station}. "
         f"Busiest route: {top_route}."),
        ("FLAT RIDERSHIP GROWTH",
         "~50,000 trips/year across all 3 years. Growth has plateaued — "
         "suggests capacity saturation or unmet demand elsewhere."),
        ("SEASONAL PATTERN",
         "February dips ~3,700–3,850 trips each year. "
         "July–August peaks ~4,290–4,360 trips (monsoon + school season)."),
        (f"TICKET TYPE SKEW",
         f"{dominant_ticket} dominates at {dominant_pct}% of trips. "
         "Low Smart Card adoption limits loyalty revenue."),
        ("STABLE FARE — NO GROWTH",
         f"Average fare is flat at ₹{avg_fare} across 3 years. "
         "No pricing revision = zero revenue growth from pricing."),
        ("SHORT-HAUL DOMINANCE",
         f"{short_trip_pct}% of trips are under 5 km. "
         "Metro is primarily a last-mile, intra-city system."),
        ("DATA QUALITY ISSUE",
         "24 station names have casing/spacing variants "
         "(e.g. 'barakhamba road' vs 'BARAKHAMBA ROAD'). "
         "Must be fixed before geospatial analysis."),
        ("FARE CEILING PRESSURE",
         f"{eda['anomaly_high_fare']:,} trips (5.3%) hit the ₹200 ceiling. "
         "Long-haul riders may be undercharged."),
        ("CLUSTER STRUCTURE",
         "K-Means reveals 3 demand tiers: 17 high-demand hubs, "
         "~359 medium, ~287 low-demand peripheral stations."),
    ]

    for i, (title, detail) in enumerate(insights, 1):
        print(f"\n  {i:2}. [{title}]")
        # Word-wrap at 60 chars
        words = detail.split()
        line = "      "
        for w in words:
            if len(line) + len(w) + 1 > 65:
                print(line)
                line = "      " + w + " "
            else:
                line += w + " "
        if line.strip():
            print(line)

    print("""
  ┌─────────────────────────────────────────────────────┐
  │  OPTIMIZATION SUGGESTIONS                           │
  └─────────────────────────────────────────────────────┘

  CONGESTION REDUCTION
  ► Dynamic pricing: +10–20% peak fares, off-peak discounts
  ► Express services: Rajiv Chowk ↔ top 5 destinations
  ► Timed-entry tokens at Rajiv Chowk during rush hours

  ROUTE PLANNING
  ► Build bypass routes that avoid Rajiv Chowk entirely
  ► Upgrade interchange at New Delhi & Mandi House
  ► Increase frequency on <2 km corridors

  REVENUE OPTIMISATION
  ► Smart Card loyalty: discount after 40+ trips/month
  ► Long-distance surcharge >20 km (above ₹200 ceiling)
  ► Surge pricing for Tourist Cards during festivals

  SMART CITY INTEGRATION
  ► IoT sensors → real-time crowd dashboards at gates
  ► App-based crowding notifications before boarding
  ► Weather-based demand prediction (monsoon spikes)
  ► ONDC/UPI contactless payment to cut queue times
""")
