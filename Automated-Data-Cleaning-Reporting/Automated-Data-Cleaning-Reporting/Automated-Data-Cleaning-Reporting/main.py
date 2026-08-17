"""
main.py
-------
Entry point for the Automated Data Cleaning & Reporting System.

Run:
    python main.py

Executes the full workflow:
    1. Load raw dataset
    2. Validate data
    3. Generate "before cleaning" data-quality report
    4. Clean data
    5. Transform data (derived date fields, formula reconciliation)
    6. Perform analysis (KPIs, product/customer/geo/time breakdowns)
    7. Generate visualizations
    8. Generate Excel report
    9. Save cleaned dataset (for Power BI / reuse)
    10. Display a completion summary
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))

from config import (  # noqa: E402
    CLEANED_FILE, POWERBI_FILE, REPORT_FILE, ensure_folders, get_logger,
)
from data_validation import DataValidationError, load_raw_data, validate_and_profile, build_quality_report  # noqa: E402
from data_cleaning import clean_pipeline  # noqa: E402
from data_analysis import run_full_analysis  # noqa: E402
from visualization import generate_all_visuals  # noqa: E402
from report_generation import generate_excel_report  # noqa: E402

logger = get_logger("main")


def print_banner(text: str):
    line = "=" * 60
    print(f"\n{line}\n{text}\n{line}")


def main():
    start_time = time.time()
    ensure_folders()
    print_banner("AUTOMATED DATA CLEANING & REPORTING SYSTEM")

    try:
        # 1. Load raw dataset
        print("\n[1/9] Loading raw dataset...")
        df_raw = load_raw_data()
        print(f"      Loaded {len(df_raw):,} rows, {len(df_raw.columns)} columns.")

        # 2 & 3. Validate + before-cleaning quality report
        print("[2/9] Validating data & building 'before cleaning' quality report...")
        quality_before = validate_and_profile(df_raw)

        # 4 & 5. Clean + transform
        print("[3/9] Cleaning and transforming data...")
        df_clean = clean_pipeline(df_raw)
        quality_after = build_quality_report(df_clean, stage="after_cleaning")
        print(f"      {len(df_raw):,} raw rows -> {len(df_clean):,} clean rows "
              f"({len(df_raw) - len(df_clean):,} removed).")

        # 6. Analysis
        print("[4/9] Running exploratory analysis...")
        analysis = run_full_analysis(df_clean)

        # 7. Visualizations
        print("[5/9] Generating visualizations...")
        generate_all_visuals(df_clean, analysis)

        # 8. Excel report
        print("[6/9] Generating Excel report...")
        generate_excel_report(df_clean, analysis, quality_before, quality_after)

        # 9. Save cleaned dataset
        print("[7/9] Saving cleaned dataset...")
        CLEANED_FILE.parent.mkdir(parents=True, exist_ok=True)
        df_clean.to_csv(CLEANED_FILE, index=False)

        print("[8/9] Saving Power BI-ready dataset...")
        df_powerbi = df_clean.copy()
        df_powerbi["Order_Date"] = df_powerbi["Order_Date"].dt.strftime("%Y-%m-%d")
        df_powerbi.to_csv(POWERBI_FILE, index=False)

        print("[9/9] Finalizing...")
        elapsed = time.time() - start_time

        # 10. Completion summary
        print_banner("PIPELINE COMPLETE")
        kpis = analysis["kpis"]
        print(f"Runtime                : {elapsed:.2f} seconds")
        print(f"Raw records             : {len(df_raw):,}")
        print(f"Clean records            : {len(df_clean):,}")
        print(f"Records removed          : {len(df_raw) - len(df_clean):,}")
        print(f"Total Revenue            : Rs. {kpis['Total Revenue']:,.2f}")
        print(f"Total Orders             : {kpis['Total Orders']:,}")
        print(f"Total Customers          : {kpis['Number of Customers']:,}")
        print(f"Average Order Value      : Rs. {kpis['Average Order Value']:,.2f}")
        print(f"\nCleaned CSV       -> {CLEANED_FILE}")
        print(f"Power BI CSV      -> {POWERBI_FILE}")
        print(f"Excel report      -> {REPORT_FILE}")
        print(f"Charts            -> visualizations/ (8 PNG files)")
        print(f"Log file          -> logs/project.log")
        print()

        logger.info("Pipeline completed successfully.")

    except DataValidationError as exc:
        logger.error(f"Validation failed: {exc}")
        print(f"\n[ERROR] Data validation failed: {exc}")
        sys.exit(1)
    except FileNotFoundError as exc:
        logger.error(f"File not found: {exc}")
        print(f"\n[ERROR] File not found: {exc}")
        sys.exit(1)
    except PermissionError as exc:
        logger.error(f"Permission error: {exc}")
        print(f"\n[ERROR] Permission denied while writing output: {exc}")
        sys.exit(1)
    except Exception as exc:  # last-resort guard so failures are logged, not silent
        logger.exception(f"Unexpected error: {exc}")
        print(f"\n[ERROR] Unexpected error: {exc}")
        print("See logs/project.log for full details.")
        sys.exit(1)


if __name__ == "__main__":
    main()
