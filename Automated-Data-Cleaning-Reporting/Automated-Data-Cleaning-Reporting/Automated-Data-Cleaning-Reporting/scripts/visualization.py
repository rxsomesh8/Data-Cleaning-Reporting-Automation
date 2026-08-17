"""
visualization.py
-----------------
Generates the 8 required business charts from analysis results and
saves them as PNG files into visualizations/.
"""

import matplotlib
matplotlib.use("Agg")  # headless backend - no display needed to save files

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

from config import VISUALS_DIR, get_logger

logger = get_logger("visualization")

sns.set_theme(style="whitegrid")
PALETTE = "viridis"


def _save(fig, filename):
    path = VISUALS_DIR / filename
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    logger.info(f"Saved chart: {path.name}")


def _currency_axis(ax, axis="y"):
    fmt = mticker.FuncFormatter(lambda x, _: f"₹{x/1000:,.0f}K")
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(fmt)


def plot_monthly_sales_trend(monthly_df):
    fig, ax = plt.subplots(figsize=(10, 5))
    labels = monthly_df["Month_Name"].str[:3] + " " + monthly_df["Year"].astype(str)
    ax.plot(labels, monthly_df["Revenue"], marker="o", color="#2b6cb0")
    ax.set_title("Monthly Sales Trend")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue")
    _currency_axis(ax)
    plt.xticks(rotation=60, ha="right")
    _save(fig, "monthly_sales.png")


def plot_category_sales(by_category_df):
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=by_category_df, x="Revenue", y="Category", hue="Category",
                palette=PALETTE, legend=False, ax=ax)
    ax.set_title("Sales by Category")
    ax.set_xlabel("Revenue")
    _currency_axis(ax, axis="x")
    _save(fig, "category_sales.png")


def plot_top_products(top10_df):
    fig, ax = plt.subplots(figsize=(9, 6))
    data = top10_df.sort_values("Revenue")
    sns.barplot(data=data, x="Revenue", y="Product_Name", hue="Product_Name",
                palette=PALETTE, legend=False, ax=ax)
    ax.set_title("Top 10 Products by Sales")
    ax.set_xlabel("Revenue")
    ax.set_ylabel("Product")
    _currency_axis(ax, axis="x")
    _save(fig, "top_products.png")


def plot_regional_sales(by_region_df):
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.barplot(data=by_region_df, x="Region", y="Revenue", hue="Region",
                palette=PALETTE, legend=False, ax=ax)
    ax.set_title("Sales by Region")
    ax.set_ylabel("Revenue")
    _currency_axis(ax)
    _save(fig, "regional_sales.png")


def plot_payment_method(df):
    fig, ax = plt.subplots(figsize=(7, 5))
    counts = df["Payment_Method"].value_counts()
    ax.pie(counts.values, labels=counts.index, autopct="%1.1f%%",
           colors=sns.color_palette(PALETTE, len(counts)))
    ax.set_title("Sales by Payment Method (Order Share)")
    _save(fig, "payment_method.png")


def plot_order_status(df):
    fig, ax = plt.subplots(figsize=(7, 5))
    counts = df["Order_Status"].value_counts()
    sns.barplot(x=counts.index, y=counts.values, hue=counts.index,
                palette=PALETTE, legend=False, ax=ax)
    ax.set_title("Order Status Distribution")
    ax.set_ylabel("Number of Orders")
    _save(fig, "order_status.png")


def plot_monthly_order_count(monthly_df):
    fig, ax = plt.subplots(figsize=(10, 5))
    labels = monthly_df["Month_Name"].str[:3] + " " + monthly_df["Year"].astype(str)
    ax.bar(labels, monthly_df["Orders"], color="#38a169")
    ax.set_title("Monthly Order Count")
    ax.set_ylabel("Orders")
    plt.xticks(rotation=60, ha="right")
    _save(fig, "monthly_order_count.png")


def plot_customer_sales_distribution(by_customer_df):
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(by_customer_df["Revenue"], bins=40, color="#805ad5", ax=ax)
    ax.set_title("Customer Sales Distribution")
    ax.set_xlabel("Revenue per Customer")
    ax.set_ylabel("Number of Customers")
    _currency_axis(ax, axis="x")
    _save(fig, "customer_sales_distribution.png")


def generate_all_visuals(df, analysis: dict):
    logger.info("=== Visualization generation started ===")
    VISUALS_DIR.mkdir(parents=True, exist_ok=True)

    plot_monthly_sales_trend(analysis["time"]["monthly"])
    plot_category_sales(analysis["product"]["by_category"])
    plot_top_products(analysis["product"]["top10_by_sales"])
    plot_regional_sales(analysis["geo"]["by_region"])
    plot_payment_method(df)
    plot_order_status(df)
    plot_monthly_order_count(analysis["time"]["monthly"])
    plot_customer_sales_distribution(analysis["customer"]["all_customers"])

    logger.info("=== Visualization generation finished: 8 charts saved ===")
