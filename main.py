# ============================================================
#  Delhi Metro — Public Transportation Analysis
#  HOW TO RUN:  python main.py
#  REQUIRES:    delhi_metro_updated.csv in this folder
# ============================================================

from src.data_loader   import load_and_clean
from src.eda           import run_eda
from src.visualizations import generate_all_charts
from src.clustering    import run_clustering
from src.insights      import print_insights
from src.report        import generate_report

import warnings
warnings.filterwarnings("ignore")

CSV_PATH = "delhi_metro_updated.csv"

def main():
    print("\n" + "="*60)
    print("   DELHI METRO — PUBLIC TRANSPORTATION ANALYSIS")
    print("="*60)

    # Step 1 — Load & clean
    print("\n[1/6]  Loading and cleaning data ...")
    df = load_and_clean(CSV_PATH)
    print(f"       ✔  {len(df):,} rows ready.\n")

    # Step 2 — EDA
    print("[2/6]  Running Exploratory Data Analysis ...")
    eda_results = run_eda(df)
    print("       ✔  EDA complete.\n")

    # Step 3 — Visualizations
    print("[3/6]  Generating visualizations → outputs/charts/ ...")
    generate_all_charts(df)
    print("       ✔  8 charts saved.\n")

    # Step 4 — Clustering
    print("[4/6]  Running K-Means station clustering ...")
    df = run_clustering(df)
    print("       ✔  Clustering complete.\n")

    # Step 5 — Insights
    print("[5/6]  Key insights:\n")
    print_insights(df, eda_results)

    # Step 6 — HTML report
    print("[6/6]  Generating HTML report → outputs/report.html ...")
    generate_report(df, eda_results)
    print("       ✔  Report saved.\n")

    print("="*60)
    print("   ALL DONE!  Open outputs/report.html in your browser.")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
