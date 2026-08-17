"""
data_cleaning.py
-----------------
The core cleaning pipeline. Each function handles ONE concern
(missing values, duplicates, text, dates, numeric validation) so the
logic stays readable and testable, then clean_pipeline() runs them
all in the right order.
"""

import numpy as np
import pandas as pd

from config import CANONICAL_CATEGORIES, CANONICAL_PAYMENT_METHODS, get_logger

logger = get_logger("data_cleaning")


# ----------------------------------------------------------------------
# 1. Duplicate handling
# ----------------------------------------------------------------------
def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    n_before = len(df)
    n_dupes = df.duplicated().sum()
    pct_dupes = (n_dupes / n_before * 100) if n_before else 0

    df = df.drop_duplicates().reset_index(drop=True)

    logger.info(
        f"Duplicates: found {n_dupes} ({pct_dupes:.2f}% of rows) — removed, "
        f"{n_before} -> {len(df)} rows"
    )
    return df


# ----------------------------------------------------------------------
# 2. Text standardization
# ----------------------------------------------------------------------
def _clean_text_series(s: pd.Series) -> pd.Series:
    """Strip whitespace and collapse internal double-spaces."""
    return (
        s.astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )


def standardize_text(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Names / cities / states -> Title Case, trimmed
    for col in ["Customer_Name", "City", "State"]:
        df[col] = _clean_text_series(df[col])
        df[col] = df[col].str.title()
        df[col] = df[col].replace({"": np.nan, "Nan": np.nan})

    # Category -> map known messy variants to a canonical value
    df["Category"] = _clean_text_series(df["Category"]).str.lower()
    df["Category"] = df["Category"].map(CANONICAL_CATEGORIES).fillna(df["Category"].str.title())

    # Sub_Category -> Title Case, trimmed
    df["Sub_Category"] = _clean_text_series(df["Sub_Category"]).str.title()

    # Payment_Method -> map known messy variants to canonical labels
    df["Payment_Method"] = _clean_text_series(df["Payment_Method"]).str.lower()
    df["Payment_Method"] = df["Payment_Method"].map(CANONICAL_PAYMENT_METHODS).fillna(
        df["Payment_Method"].str.title()
    )

    # Order_Status / Gender -> Title Case, trimmed
    for col in ["Order_Status", "Gender"]:
        df[col] = _clean_text_series(df[col]).str.title()
        df[col] = df[col].replace({"": np.nan, "Nan": np.nan})

    logger.info("Text columns standardized (trimmed + consistent casing/category mapping).")
    return df


# ----------------------------------------------------------------------
# 3. Date cleaning
# ----------------------------------------------------------------------
def clean_dates(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    parsed = pd.to_datetime(df["Order_Date"], errors="coerce", format="mixed")
    n_invalid = parsed.isna().sum()

    df["Order_Date"] = parsed

    # Rows with an unrecoverable date are dropped: a sale with no valid
    # date can't be placed in any time-based analysis or KPI, so keeping
    # it would silently corrupt every Month/Quarter/Year breakdown.
    before = len(df)
    df = df.dropna(subset=["Order_Date"]).reset_index(drop=True)
    logger.info(f"Dates: {n_invalid} invalid/missing dates found, {before - len(df)} rows removed.")

    df["Year"] = df["Order_Date"].dt.year
    df["Month"] = df["Order_Date"].dt.month
    df["Month_Name"] = df["Order_Date"].dt.strftime("%B")
    df["Quarter"] = df["Order_Date"].dt.quarter
    df["Day"] = df["Order_Date"].dt.day
    df["Day_Name"] = df["Order_Date"].dt.strftime("%A")

    logger.info("Derived date fields created: Year, Month, Month_Name, Quarter, Day, Day_Name.")
    return df


# ----------------------------------------------------------------------
# 4. Numeric validation & correction
# ----------------------------------------------------------------------
def clean_numeric_fields(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    for col in ["Age", "Quantity", "Unit_Price", "Discount", "Sales"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Quantity must be a positive integer -> invalid rows are dropped,
    # since a sale with 0 or negative items sold isn't a real transaction.
    before = len(df)
    invalid_qty = (df["Quantity"] <= 0) | df["Quantity"].isna()
    n_invalid_qty = invalid_qty.sum()
    df = df.loc[~invalid_qty].reset_index(drop=True)
    logger.info(f"Quantity: {n_invalid_qty} invalid rows (<=0 or non-numeric) removed.")

    # Unit_Price cannot be negative -> take absolute value (likely a sign
    # entry error rather than genuinely bad data, so we recover the row).
    n_neg_price = (df["Unit_Price"] < 0).sum()
    df["Unit_Price"] = df["Unit_Price"].abs()
    logger.info(f"Unit_Price: {n_neg_price} negative values corrected via absolute value.")

    # Discount must be within 0-100 -> clip to valid range rather than
    # drop, since the order itself is still legitimate.
    n_bad_discount = (((df["Discount"] < 0) | (df["Discount"] > 100)) & df["Discount"].notna()).sum()
    df["Discount"] = df["Discount"].clip(lower=0, upper=100)
    logger.info(f"Discount: {n_bad_discount} out-of-range values clipped to [0, 100].")

    logger.info(f"Numeric validation complete: {before} -> {len(df)} rows.")
    return df


# ----------------------------------------------------------------------
# 5. Sales formula reconciliation
# ----------------------------------------------------------------------
def reconcile_sales(df: pd.DataFrame, tolerance: float = 1.0) -> pd.DataFrame:
    """
    Business rule: Sales = Quantity x Unit_Price x (1 - Discount/100).

    Any row where recorded Sales differs from the expected value by more
    than `tolerance` (absolute currency units, to allow for rounding) is
    corrected to the formula-derived value. This documents and enforces
    a single, consistent source of truth for revenue figures.
    """
    df = df.copy()
    expected_sales = (df["Quantity"] * df["Unit_Price"] * (1 - df["Discount"].fillna(0) / 100)).round(2)

    mismatch = (df["Sales"] - expected_sales).abs() > tolerance
    n_mismatch = int(mismatch.sum())

    df.loc[mismatch, "Sales"] = expected_sales[mismatch]
    df["Sales"] = df["Sales"].fillna(expected_sales)

    logger.info(
        f"Sales reconciliation: {n_mismatch} rows did not match "
        f"Quantity x Unit_Price x (1 - Discount/100); corrected to the formula value."
    )
    return df


# ----------------------------------------------------------------------
# 6. Missing value treatment
# ----------------------------------------------------------------------
def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    missing_before = df.isna().sum()
    missing_before = missing_before[missing_before > 0]
    logger.info(f"Missing values before treatment:\n{missing_before.to_string()}")

    # Numeric: Age -> median (robust to outliers, keeps distribution realistic)
    if "Age" in df.columns:
        median_age = df["Age"].median()
        df["Age"] = df["Age"].fillna(median_age)
        df["Age"] = df["Age"].round().astype(int)

    # Discount: missing means "no discount applied" is NOT assumed blindly;
    # instead we use the median discount actually offered, since a blank
    # field in this dataset reflects an unrecorded value, not a zero.
    if "Discount" in df.columns:
        median_discount = df["Discount"].median()
        df["Discount"] = df["Discount"].fillna(median_discount)

    # Categorical: Gender -> mode is a reasonable single-category fill
    if "Gender" in df.columns:
        mode_gender = df["Gender"].mode(dropna=True)
        df["Gender"] = df["Gender"].fillna(mode_gender.iloc[0] if not mode_gender.empty else "Unknown")

    # Customer_Name: cannot be guessed -> explicit "Unknown" placeholder
    # rather than dropping the row, since the transaction/revenue is
    # still valid business data even without a legible customer name.
    if "Customer_Name" in df.columns:
        df["Customer_Name"] = df["Customer_Name"].fillna("Unknown")

    missing_after = df.isna().sum().sum()
    logger.info(f"Missing values handled. Remaining missing cells: {missing_after}")
    return df


# ----------------------------------------------------------------------
# Orchestration
# ----------------------------------------------------------------------
def clean_pipeline(df: pd.DataFrame) -> pd.DataFrame:
    """Runs every cleaning step in a sensible, dependency-respecting order."""
    logger.info("=== Cleaning pipeline started ===")

    df = remove_duplicates(df)
    df = standardize_text(df)
    df = clean_dates(df)
    df = clean_numeric_fields(df)
    df = reconcile_sales(df)
    df = handle_missing_values(df)

    # Final safety net: drop any row still missing a truly critical
    # identifier (should be rare after the steps above).
    before = len(df)
    df = df.dropna(subset=["Order_ID", "Customer_ID", "Product_ID"]).reset_index(drop=True)
    if before != len(df):
        logger.info(f"Removed {before - len(df)} rows missing critical identifiers.")

    logger.info(f"=== Cleaning pipeline finished: {len(df):,} clean rows remain ===")
    return df
