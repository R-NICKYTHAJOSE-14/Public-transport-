# ============================================================
#  src/report.py
#  Generates a self-contained HTML report → outputs/report.html
# ============================================================

import os
import base64
import pandas as pd
from datetime import date

CHART_DIR  = os.path.join("outputs", "charts")
OUTPUT_DIR = "outputs"

CHART_FILES = [
    ("fig1_busiest_stations.png",  "Top 10 Busiest Origin Stations",
     "Rajiv Chowk accounts for 10.4% of all trips — 3× the next busiest station. "
     "This extreme concentration creates a single point of failure for the network."),
    ("fig2_monthly_trend.png",     "Monthly Trip Volume (2022–2024)",
     "Ridership is remarkably consistent year-over-year. February dips each year "
     "(shorter month, fewer workdays). July–August peaks align with the monsoon season "
     "when commuters prefer metro over flooded roads."),
    ("fig3_ticket_type.png",       "Ticket Type Distribution",
     "Tourist Cards dominate at 39.5%, followed by Single (24.9%) and Smart Card (24.8%). "
     "The low Smart Card adoption (less than 25%) represents an untapped loyalty revenue opportunity."),
    ("fig4_heatmaps.png",          "Heatmaps: Month × Year & Conditions × Year",
     "Trips are distributed uniformly across all months and conditions — no single period "
     "dominates. This indicates stable, habitual commuter behaviour rather than event-driven ridership."),
    ("fig5_distance_fare.png",     "Distance Band & Fare Distribution",
     "60% of trips are under 5 km, confirming the metro's role as a last-mile system. "
     "Fares are uniformly distributed between ₹10–₹200, suggesting a distance-independent "
     "tiered pricing model."),
    ("fig6_top_routes.png",        "Top 10 Routes by Trip Count",
     "Every top-10 route originates at Rajiv Chowk. No other station even appears "
     "in the top-10 origins list — a clear operational bottleneck requiring bypass infrastructure."),
    ("fig7_clustering.png",        "Station Clustering — K-Means (k=3)",
     "Three demand tiers emerge: 17 high-demand hubs, ~359 medium stations, and ~287 "
     "low-demand peripheral stations. The long tail of underutilised stations represents "
     "a significant service efficiency concern."),
    ("fig8_yearly_comparison.png", "Year-on-Year Comparison",
     "Trips, passengers, and fares are all flat across 2022–2024. This plateau in growth "
     "signals either capacity saturation at key stations or untapped demand in underserved areas."),
]


def _img_tag(filename: str) -> str:
    """Embed chart as base64 so the HTML is fully self-contained."""
    path = os.path.join(CHART_DIR, filename)
    if not os.path.exists(path):
        return f'<p style="color:#c8432b">Chart not found: {filename}</p>'
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    return f'<img src="data:image/png;base64,{b64}" style="width:100%;border-radius:8px">'


def generate_report(df: pd.DataFrame, eda: dict) -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # ── Compute summary stats ─────────────────────────────────
    total_trips    = f"{len(df):,}"
    total_pass     = f"{int(df['Passengers'].sum()):,}"
    avg_fare       = f"₹{df['Fare'].mean():.2f}"
    avg_dist       = f"{df['Distance_km'].mean():.2f} km"
    top_station    = df["From_Station"].value_counts().index[0]
    top_station_n  = f"{int(df['From_Station'].value_counts().iloc[0]):,}"
    top_ticket     = df["Ticket_Type"].value_counts().index[0]
    top_ticket_pct = f"{df['Ticket_Type'].value_counts().iloc[0]/len(df)*100:.1f}%"
    date_range     = (f"{df['Date'].min().strftime('%d %b %Y')} "
                      f"— {df['Date'].max().strftime('%d %b %Y')}")

    # ── Yearly table rows ─────────────────────────────────────
    yearly = df.groupby("Year").agg(
        Trips=("TripID","count"),
        Passengers=("Passengers","sum"),
        Avg_Fare=("Fare","mean"),
        Avg_Distance=("Distance_km","mean"),
    ).round(2)
    yearly_rows = ""
    for yr, row in yearly.iterrows():
        yearly_rows += (
            f"<tr><td>{yr}</td><td>{int(row['Trips']):,}</td>"
            f"<td>{int(row['Passengers']):,}</td>"
            f"<td>₹{row['Avg_Fare']:.2f}</td>"
            f"<td>{row['Avg_Distance']:.2f} km</td></tr>\n"
        )

    # ── Chart sections ────────────────────────────────────────
    chart_sections = ""
    for i, (fname, title, insight) in enumerate(CHART_FILES, 1):
        chart_sections += f"""
        <section class="chart-section">
          <div class="chart-header">
            <span class="chart-num">0{i}</span>
            <h2>{title}</h2>
          </div>
          <div class="chart-img">{_img_tag(fname)}</div>
          <p class="insight"><span class="insight-label">Insight</span>{insight}</p>
        </section>
        """

    # ── HTML ──────────────────────────────────────────────────
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Delhi Metro — Public Transportation Analysis</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Sans:wght@300;400;500&display=swap');
  :root {{
    --ink:#0d1117; --ink-soft:#3a3f47; --ink-muted:#6b7280;
    --bg:#f5f4f0; --surface:#ffffff; --border:rgba(0,0,0,.08);
    --red:#c8432b; --blue:#1a56a0; --green:#1e7e5c; --amber:#b87800;
  }}
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{font-family:'DM Sans',sans-serif;background:var(--bg);color:var(--ink);font-size:16px;line-height:1.6}}
  /* HERO */
  .hero{{background:var(--ink);color:#fff;padding:72px 56px 56px;position:relative;overflow:hidden}}
  .hero::before{{content:'';position:absolute;top:-80px;right:-60px;width:400px;height:400px;border-radius:50%;border:1.5px solid rgba(255,255,255,.06)}}
  .hero-label{{font-family:'Syne',sans-serif;font-size:11px;letter-spacing:.15em;text-transform:uppercase;color:rgba(255,255,255,.4);margin-bottom:18px}}
  .hero h1{{font-family:'Syne',sans-serif;font-size:clamp(28px,5vw,60px);font-weight:800;line-height:1.1;max-width:600px;margin-bottom:20px}}
  .hero h1 span{{color:var(--red)}}
  .hero p{{color:rgba(255,255,255,.55);max-width:520px;font-size:15px;font-weight:300}}
  .hero-meta{{margin-top:36px;display:flex;gap:28px;flex-wrap:wrap}}
  .hero-meta-item label{{display:block;font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:rgba(255,255,255,.3);margin-bottom:4px}}
  .hero-meta-item span{{font-family:'Syne',sans-serif;font-size:18px;font-weight:700;color:#fff}}
  /* LAYOUT */
  .container{{max-width:1100px;margin:0 auto;padding:52px 48px}}
  /* KPI */
  .kpi-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:14px;margin-bottom:52px}}
  .kpi{{background:var(--surface);border-radius:10px;padding:22px;border:1px solid var(--border)}}
  .kpi-label{{font-size:11px;letter-spacing:.07em;text-transform:uppercase;color:var(--ink-muted);margin-bottom:8px}}
  .kpi-value{{font-family:'Syne',sans-serif;font-size:28px;font-weight:700;line-height:1;margin-bottom:4px}}
  .kpi-sub{{font-size:12px;color:var(--ink-muted)}}
  .red{{color:var(--red)}} .blue{{color:var(--blue)}} .green{{color:var(--green)}} .amber{{color:var(--amber)}}
  /* TABLE */
  .table-card{{background:var(--surface);border-radius:10px;border:1px solid var(--border);overflow:hidden;margin-bottom:52px}}
  .table-title{{padding:20px 24px;font-family:'Syne',sans-serif;font-size:16px;font-weight:700;border-bottom:1px solid var(--border)}}
  table{{width:100%;border-collapse:collapse;font-size:14px}}
  th{{text-align:left;padding:12px 20px;font-size:11px;letter-spacing:.07em;text-transform:uppercase;color:var(--ink-muted);border-bottom:1.5px solid var(--border)}}
  td{{padding:13px 20px;border-bottom:1px solid var(--border);color:var(--ink-soft)}}
  tr:last-child td{{border-bottom:none}}
  td:first-child{{font-weight:500;color:var(--ink)}}
  /* CHARTS */
  .chart-section{{background:var(--surface);border-radius:12px;border:1px solid var(--border);padding:32px;margin-bottom:24px}}
  .chart-header{{display:flex;align-items:baseline;gap:14px;margin-bottom:24px}}
  .chart-num{{font-family:'Syne',sans-serif;font-size:13px;font-weight:700;color:var(--red)}}
  .chart-header h2{{font-family:'Syne',sans-serif;font-size:20px;font-weight:700}}
  .chart-img{{margin-bottom:18px}}
  .insight{{background:#f8f7f3;border-left:3px solid var(--red);border-radius:0 8px 8px 0;padding:14px 18px;font-size:14px;color:var(--ink-soft)}}
  .insight-label{{display:inline-block;font-family:'Syne',sans-serif;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.07em;color:var(--red);margin-right:10px}}
  /* CONCLUSION */
  .conclusion{{background:var(--ink);color:#fff;border-radius:12px;padding:40px;margin-top:8px}}
  .conclusion h2{{font-family:'Syne',sans-serif;font-size:22px;font-weight:800;margin-bottom:20px}}
  .rec-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin-top:24px}}
  .rec{{background:rgba(255,255,255,.06);border-radius:8px;padding:18px}}
  .rec h4{{font-family:'Syne',sans-serif;font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:rgba(255,255,255,.45);margin-bottom:8px}}
  .rec p{{font-size:13px;color:rgba(255,255,255,.7);line-height:1.6}}
  footer{{text-align:center;padding:32px;font-size:12px;color:var(--ink-muted)}}
</style>
</head>
<body>

<header class="hero">
  <p class="hero-label">Engineering Project Report · Public Transportation Analysis</p>
  <h1>Delhi Metro<br><span>Ridership &amp; Fare</span><br>Analysis Report</h1>
  <p>A comprehensive end-to-end analysis of 150,000 trips across the Delhi Metro network — covering data cleaning, EDA, visualizations, clustering, and optimization recommendations.</p>
  <div class="hero-meta">
    <div class="hero-meta-item"><label>Period</label><span>{date_range}</span></div>
    <div class="hero-meta-item"><label>Total Trips</label><span>{total_trips}</span></div>
    <div class="hero-meta-item"><label>Total Passengers</label><span>{total_pass}</span></div>
    <div class="hero-meta-item"><label>Generated</label><span>{date.today().strftime('%d %b %Y')}</span></div>
  </div>
</header>

<main class="container">

  <!-- KPIs -->
  <div class="kpi-grid">
    <div class="kpi"><p class="kpi-label">Total Trips</p><p class="kpi-value red">{total_trips}</p><p class="kpi-sub">Across 3 years</p></div>
    <div class="kpi"><p class="kpi-label">Total Passengers</p><p class="kpi-value blue">{total_pass}</p><p class="kpi-sub">Avg 20 per trip</p></div>
    <div class="kpi"><p class="kpi-label">Average Fare</p><p class="kpi-value green">{avg_fare}</p><p class="kpi-sub">Flat across all years</p></div>
    <div class="kpi"><p class="kpi-label">Average Distance</p><p class="kpi-value amber">{avg_dist}</p><p class="kpi-sub">Short-haul dominant</p></div>
    <div class="kpi"><p class="kpi-label">Busiest Station</p><p class="kpi-value red">{top_station}</p><p class="kpi-sub">{top_station_n} origin trips</p></div>
    <div class="kpi"><p class="kpi-label">Top Ticket Type</p><p class="kpi-value blue">{top_ticket}</p><p class="kpi-sub">{top_ticket_pct} of all trips</p></div>
  </div>

  <!-- Yearly Table -->
  <div class="table-card">
    <p class="table-title">Year-on-Year Summary</p>
    <table>
      <thead><tr><th>Year</th><th>Trips</th><th>Passengers</th><th>Avg Fare</th><th>Avg Distance</th></tr></thead>
      <tbody>{yearly_rows}</tbody>
    </table>
  </div>

  <!-- Charts -->
  {chart_sections}

  <!-- Conclusion -->
  <div class="conclusion">
    <h2>Conclusion &amp; Recommendations</h2>
    <p style="color:rgba(255,255,255,.6);font-size:15px;max-width:680px">
      The Delhi Metro network (2022–2024) shows stable, predictable ridership but suffers
      from extreme hub concentration at Rajiv Chowk, flat revenue growth, and a large tail
      of underutilised peripheral stations.
    </p>
    <div class="rec-grid">
      <div class="rec"><h4>Decongest Hub</h4><p>Build bypass routes and express services to reduce Rajiv Chowk single-node dependency.</p></div>
      <div class="rec"><h4>Dynamic Pricing</h4><p>Peak surcharge (+10–20%) and off-peak discounts to shift and spread demand.</p></div>
      <div class="rec"><h4>Loyalty Programme</h4><p>Smart Card discounts after 40+ trips/month to convert 65% casual ticket users.</p></div>
      <div class="rec"><h4>Revenue Ceiling</h4><p>Introduce long-distance surcharge for trips above 20 km exceeding the ₹200 cap.</p></div>
      <div class="rec"><h4>Smart City IoT</h4><p>Deploy real-time crowd dashboards, app notifications, and contactless ONDC payment.</p></div>
      <div class="rec"><h4>Data Quality</h4><p>Standardize all 24 station name variants before any geospatial or BI integration.</p></div>
    </div>
  </div>

</main>

<footer>Delhi Metro Public Transportation Analysis · Generated {date.today().strftime('%d %B %Y')} · dataset: delhi_metro_updated.csv</footer>
</body>
</html>"""

    out_path = os.path.join(OUTPUT_DIR, "report.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"       saved → {out_path}")
