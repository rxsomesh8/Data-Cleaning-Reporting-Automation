"""
config.py
---------
Central place for file paths and shared constants so no other module
hardcodes paths. Uses pathlib so it works the same on Windows/Mac/Linux.
"""

import logging
from pathlib import Path

# ----------------------------------------------------------------------
# Folders (all resolved relative to the project root, not the CWD)
# ----------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_RAW_DIR = BASE_DIR / "data" / "raw"
DATA_PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORTS_DIR = BASE_DIR / "reports"
VISUALS_DIR = BASE_DIR / "visualizations"
LOGS_DIR = BASE_DIR / "logs"

RAW_FILE = DATA_RAW_DIR / "raw_sales_data.csv"
CLEANED_FILE = DATA_PROCESSED_DIR / "cleaned_sales_data.csv"
POWERBI_FILE = DATA_PROCESSED_DIR / "powerbi_sales_data.csv"
REPORT_FILE = REPORTS_DIR / "automated_report.xlsx"
LOG_FILE = LOGS_DIR / "project.log"

REQUIRED_COLUMNS = [
    "Order_ID", "Order_Date", "Customer_ID", "Customer_Name", "Gender", "Age",
    "Product_ID", "Product_Name", "Category", "Sub_Category", "Quantity",
    "Unit_Price", "Discount", "Sales", "Payment_Method", "City", "State",
    "Region", "Order_Status",
]

# Canonical values used to standardize inconsistent text entries
CANONICAL_PAYMENT_METHODS = {
    "credit card": "Credit Card",
    "debit card": "Debit Card",
    "upi": "UPI",
    "net banking": "Net Banking",
    "cash on delivery": "Cash on Delivery",
    "cod": "Cash on Delivery",
    "wallet": "Wallet",
}

CANONICAL_CATEGORIES = {
    "electronics": "Electronics",
    "electronic": "Electronics",
    "fashion": "Fashion",
    "home & kitchen": "Home & Kitchen",
    "home and kitchen": "Home & Kitchen",
    "sports": "Sports",
    "beauty": "Beauty",
    "books": "Books",
}


def ensure_folders():
    """Create every project folder if it doesn't already exist."""
    for folder in [DATA_RAW_DIR, DATA_PROCESSED_DIR, REPORTS_DIR, VISUALS_DIR, LOGS_DIR]:
        folder.mkdir(parents=True, exist_ok=True)


def get_logger(name: str) -> logging.Logger:
    """
    Returns a logger that writes to logs/project.log AND prints to console.
    Safe to call from multiple modules — handlers are only added once.
    """
    ensure_folders()
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
        file_handler.setFormatter(formatter)

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger
