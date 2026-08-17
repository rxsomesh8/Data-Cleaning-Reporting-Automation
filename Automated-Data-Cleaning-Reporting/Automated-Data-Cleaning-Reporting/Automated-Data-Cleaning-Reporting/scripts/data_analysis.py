"""
data_analysis.py
-----------------
Exploratory analysis on the CLEANED dataset: business KPIs, product,
customer, geographic, and time-based breakdowns. Every function
returns a plain dict or DataFrame so report_generation.py can drop the
results straight into Excel sheets.
"""

import pandas as pd

from config import get_logger

logger = get_logger("data_analysis")


def calculate_kpis(df: pd.DataFrame) -> dict:
    total_orders = df["Order_ID"].nunique()
    repeat_customers = (df.groupby("Customer_ID")["Order_ID"].nunique() > 1).sum()

    kpis = {
        "Total Revenue": round(df["Sales"].sum(), 2),
        "Total Orders": int(total_orders),
        "Total Quantity Sold": int(df["Quantity"].sum()),
        "Average Order Value": round(df["Sales"].sum() / total_orders, 2) if total_orders else 0,
        "Average Discount": round(df["Discount"].mean(), 2),
        "Number of Customers": int(df["Customer_ID"].nunique()),
        "Number of Products": int(df["Product_ID"].nunique()),
        "Repeat Customers": int(repeat_customers),
    }
    logger.info(f"KPIs calculated: {kpis}")
    return kpis


def product_analysis(df: pd.DataFrame) -> dict:
    by_product = (
        df.groupby(["Product_ID", "Product_Name", "Category"])
        .agg(Revenue=("Sales", "sum"), Quantity=("Quantity", "sum"), Orders=("Order_ID", "nunique"))
        .reset_index()
    )

    top10_by_sales = by_product.sort_values("Revenue", ascending=False).head(10)
    top10_by_qty = by_product.sort_values("Quantity", ascending=False).head(10)
    lowest_performers = by_product.sort_values("Revenue", ascending=True).head(10)

    by_category = df.groupby("Category").agg(Revenue=("Sales", "sum"), Quantity=("Quantity", "sum")).reset_index()
    by_category = by_category.sort_values("Revenue", ascending=False)

    by_subcategory = (
        df.groupby(["Category", "Sub_Category"])
        .agg(Revenue=("Sales", "sum"), Quantity=("Quantity", "sum"))
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )

    by_product["Rank"] = by_product["Revenue"].rank(ascending=False, method="min").astype(int)

    logger.info("Product analysis complete (top/bottom performers, category & sub-category rollups).")
    return {
        "all_products": by_product.sort_values("Revenue", ascending=False),
        "top10_by_sales": top10_by_sales,
        "top10_by_qty": top10_by_qty,
        "lowest_performers": lowest_performers,
        "by_category": by_category,
        "by_subcategory": by_subcategory,
    }


def customer_analysis(df: pd.DataFrame) -> dict:
    by_customer = (
        df.groupby(["Customer_ID", "Customer_Name"])
        .agg(Revenue=("Sales", "sum"), Orders=("Order_ID", "nunique"))
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )

    top10_customers = by_customer.head(10)
    repeat_vs_onetime = by_customer["Orders"].apply(lambda x: "Repeat" if x > 1 else "One-time").value_counts()

    logger.info("Customer analysis complete.")
    return {
        "all_customers": by_customer,
        "top10_customers": top10_customers,
        "repeat_vs_onetime": repeat_vs_onetime,
    }


def geographic_analysis(df: pd.DataFrame) -> dict:
    by_state = df.groupby("State").agg(Revenue=("Sales", "sum"), Orders=("Order_ID", "nunique")).reset_index()
    by_city = df.groupby("City").agg(Revenue=("Sales", "sum"), Orders=("Order_ID", "nunique")).reset_index()
    by_region = df.groupby("Region").agg(Revenue=("Sales", "sum"), Orders=("Order_ID", "nunique")).reset_index()

    logger.info("Geographic analysis complete.")
    return {
        "by_state": by_state.sort_values("Revenue", ascending=False),
        "by_city": by_city.sort_values("Revenue", ascending=False).head(15),
        "by_region": by_region.sort_values("Revenue", ascending=False),
    }


def time_analysis(df: pd.DataFrame) -> dict:
    daily = df.groupby(df["Order_Date"].dt.date).agg(Revenue=("Sales", "sum")).reset_index()

    monthly = (
        df.groupby(["Year", "Month", "Month_Name"])
        .agg(Orders=("Order_ID", "nunique"), Quantity=("Quantity", "sum"), Revenue=("Sales", "sum"))
        .reset_index()
        .sort_values(["Year", "Month"])
    )
    monthly["Average_Order_Value"] = (monthly["Revenue"] / monthly["Orders"]).round(2)
    monthly["Monthly_Growth_%"] = monthly["Revenue"].pct_change().mul(100).round(2)

    quarterly = df.groupby(["Year", "Quarter"]).agg(Revenue=("Sales", "sum")).reset_index()
    yearly = df.groupby("Year").agg(Revenue=("Sales", "sum")).reset_index()

    logger.info("Time-based analysis complete (daily, monthly, quarterly, yearly).")
    return {
        "daily": daily,
        "monthly": monthly,
        "quarterly": quarterly,
        "yearly": yearly,
    }


def run_full_analysis(df: pd.DataFrame) -> dict:
    """Runs every analysis function and bundles results into one dict."""
    logger.info("=== Analysis started ===")
    results = {
        "kpis": calculate_kpis(df),
        "product": product_analysis(df),
        "customer": customer_analysis(df),
        "geo": geographic_analysis(df),
        "time": time_analysis(df),
    }
    logger.info("=== Analysis finished ===")
    return results
