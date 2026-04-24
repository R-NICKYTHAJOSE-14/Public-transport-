# Delhi Metro — Public Transportation Analysis

End-to-end data analysis project covering EDA, visualizations, clustering, and a self-contained HTML report.

## Folder Structure

```
delhi_metro_project/
│
├── main.py                  ← ENTRY POINT — run this
├── requirements.txt
├── delhi_metro_updated.csv  ← place your CSV here
│
├── src/
│   ├── data_loader.py       ← load, clean, type-cast data
│   ├── eda.py               ← exploratory data analysis
│   ├── visualizations.py    ← all 8 charts (matplotlib/seaborn)
│   ├── clustering.py        ← K-Means station clustering
│   ├── insights.py          ← key findings + recommendations
│   └── report.py            ← HTML report generator
│
├── outputs/
│   ├── charts/              ← 8 PNG charts (auto-created)
│   └── report.html          ← self-contained HTML report (auto-created)
│
└── .vscode/
    ├── launch.json          ← F5 one-click run in VSCode
    └── settings.json
```

## Quick Start (VSCode)

1. Copy `delhi_metro_updated.csv` into this folder.
2. Open the folder in VSCode.
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Press **F5** — or run in terminal:
   ```
   python main.py
   ```
5. Open `outputs/report.html` in your browser.

## What Gets Generated

| Output | Description |
|--------|-------------|
| `outputs/charts/fig1_busiest_stations.png` | Top 10 origin stations |
| `outputs/charts/fig2_monthly_trend.png` | Monthly trips 2022–2024 |
| `outputs/charts/fig3_ticket_type.png` | Ticket type pie chart |
| `outputs/charts/fig4_heatmaps.png` | Month×Year + Remarks×Year heatmaps |
| `outputs/charts/fig5_distance_fare.png` | Distance bands + fare histogram |
| `outputs/charts/fig6_top_routes.png` | Top 10 routes |
| `outputs/charts/fig7_clustering.png` | K-Means station clustering |
| `outputs/charts/fig8_yearly_comparison.png` | Year-on-year comparison |
| `outputs/report.html` | Full self-contained HTML report |

## Dataset Columns

| Column | Type | Description |
|--------|------|-------------|
| TripID | int | Unique trip identifier |
| Date | datetime | Trip date (2022-01-01 to 2024-12-30) |
| From_Station | str | Origin station name |
| To_Station | str | Destination station (24 hub stations) |
| Distance_km | float | Trip distance in kilometres |
| Fare | float | Total fare in Indian Rupees |
| Cost_per_passenger | float | Fare ÷ Passengers |
| Passengers | float | Number of passengers on trip |
| Ticket_Type | str | Tourist Card / Single / Smart Card / Return |
| Remarks | str | off-peak / peak / weekend / festival / maintenance |

## Key Findings

- **150,000 trips** · Jan 2022 – Dec 2024 · 2.97M total passengers
- **Rajiv Chowk** handles 10.4% of all trips — single biggest bottleneck
- **Average fare ₹105** — unchanged across 3 years
- **60% of trips under 5 km** — last-mile use case dominates
- **3 demand tiers** via K-Means: 17 high-demand hubs, ~359 medium, ~287 low
