"""
data_validation.py
-------------------
Sanity-checks the raw data BEFORE cleaning begins, and builds the
"before cleaning" half of the data-quality report.
"""

import pandas as pd

from config import REQUIRED_COLUMNS, RAW_FILE, get_logger

logger = get_logger("data_validation")


class DataValidationError(Exception):
    """Raised when the raw dataset fails a critical validation check."""


def load_raw_data(path=RAW_FILE) -> pd.DataFrame:
    """
    Loads the raw CSV with error handling for the most common real-world
    failure modes: missing file, wrong format, empty file.
    """
    if not path.exists():
        logger.error(f"Raw data file not found at: {path}")
        raise DataValidationError(
            f"Input file not found: {path}\n"
            f"Run 'python scripts/generate_dataset.py' first, or place your "
            f"own CSV at that path."
        )

    if path.suffix.lower() != ".csv":
        logger.error(f"Unsupported file format: {path.suffix}")
        raise DataValidationError(f"Expected a .csv file, got: {path.suffix}")

    try:
        df = pd.read_csv(path)
    except pd.errors.EmptyDataError as exc:
        logger.error("The raw data file is empty.")
        raise DataValidationError("The input CSV file has no data.") from exc
    except pd.errors.ParserError as exc:
        logger.error(f"Could not parse CSV: {exc}")
        raise DataValidationError(f"The CSV file appears to be malformed: {exc}") from exc

    if df.empty:
        logger.error("Loaded dataframe has zero rows.")
        raise DataValidationError("The dataset was loaded but contains zero rows.")

    logger.info(f"Dataset loaded successfully: {len(df):,} rows, {len(df.columns)} columns")
    return df


def validate_columns(df: pd.DataFrame) -> None:
    """Confirms every required business column is present."""
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        logger.error(f"Missing required columns: {missing_cols}")
        raise DataValidationError(
            f"The dataset is missing required column(s): {missing_cols}"
        )
    logger.info("All required columns are present.")


def profile_numeric_issues(df: pd.DataFrame) -> dict:
    """Counts numeric business-rule violations, used in the quality report."""
    issues = {}

    quantity = pd.to_numeric(df["Quantity"], errors="coerce")
    issues["invalid_quantity"] = int(((quantity <= 0) | quantity.isna()).sum())

    unit_price = pd.to_numeric(df["Unit_Price"], errors="coerce")
    issues["invalid_unit_price"] = int(((unit_price < 0) | unit_price.isna()).sum())

    discount = pd.to_numeric(df["Discount"], errors="coerce")
    issues["invalid_discount"] = int((((discount < 0) | (discount > 100)) & discount.notna()).sum())

    sales = pd.to_numeric(df["Sales"], errors="coerce")
    issues["invalid_sales"] = int(((sales < 0) | sales.isna()).sum())

    return issues


def profile_dates(df: pd.DataFrame) -> int:
    """Returns the count of Order_Date values that fail to parse."""
    parsed = pd.to_datetime(df["Order_Date"], errors="coerce", format="mixed")
    return int(parsed.isna().sum())


def build_quality_report(df: pd.DataFrame, stage: str) -> dict:
    """
    Produces a dictionary summary of data quality at a given pipeline
    stage ('before' or 'after'), used to populate the Excel Data Quality
    sheet and the console summary.
    """
    numeric_issues = profile_numeric_issues(df)
    report = {
        "stage": stage,
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "missing_values_total": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "invalid_dates": profile_dates(df),
        **numeric_issues,
    }
    logger.info(f"Quality report [{stage}]: {report}")
    return report


def validate_and_profile(df: pd.DataFrame) -> dict:
    """Runs full validation and returns the 'before' quality report."""
    validate_columns(df)
    report = build_quality_report(df, stage="before_cleaning")
    return report
