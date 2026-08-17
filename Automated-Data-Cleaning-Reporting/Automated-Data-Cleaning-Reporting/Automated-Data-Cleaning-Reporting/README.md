# Automated Data Cleaning & Reporting System

An end-to-end Python pipeline that takes a messy, real-world-style e-commerce sales dataset and turns it into a validated, cleaned dataset, a set of business charts, and a formatted Excel report — with a Power BI dashboard built on top.

```
Raw Dataset → Validation → Cleaning → Transformation → Analysis → Excel Report → Power BI Dashboard
```

## Overview

Retail and e-commerce data is rarely analysis-ready: it has missing values, duplicate rows, inconsistent text formatting, invalid dates, and numbers that don't add up. This project simulates that reality and builds a repeatable, automated system to fix it — the kind of data-cleaning-to-reporting workflow a data analyst does on the job.

## Problem Statement

A retail business has 8,000+ raw sales transaction records scattered with data-entry errors: blank fields, duplicate orders, "electronics" vs "Electronics" vs "ELECTRONICS", malformed dates, negative prices, and revenue figures that don't match `Quantity × Unit Price × (1 − Discount)`. Analysts need a trustworthy, single source of truth before they can report KPIs to stakeholders.

## Objectives

- Detect and quantify data-quality issues before touching anything
- Apply defensible, documented cleaning rules (not blind zero-filling)
- Produce a transparent before/after data-quality comparison
- Calculate core business KPIs and product/customer/geographic/time breakdowns
- Auto-generate a formatted, multi-sheet Excel report
- Auto-generate supporting charts
- Provide a clean CSV for a Power BI dashboard
- Do all of this with one command: `python main.py`

## Features

- **Validation** — checks the input file exists, is a CSV, has all required columns, and isn't empty before any cleaning begins
- **Cleaning** — duplicate removal, text standardization, date parsing with derived fields, numeric range validation, and Sales-formula reconciliation
- **Data quality reporting** — before vs. after comparison of missing values, duplicates, invalid dates, and invalid numeric values
- **Analysis** — 8 core KPIs plus product, customer, geographic, and time-based breakdowns
- **Visualization** — 8 business charts saved as PNGs
- **Excel reporting** — a 7-sheet workbook with headers, currency formatting, freeze panes, filters, and conditional formatting
- **Power BI-ready export** — a clean CSV formatted for direct import
- **Logging** — every pipeline step is logged to `logs/project.log`
- **Error handling** — missing files, bad formats, missing columns, and empty datasets all fail with clear messages instead of crashing

## Technology Stack

| Purpose | Tool |
|---|---|
| Language | Python 3 |
| Data manipulation | Pandas, NumPy |
| Excel generation | OpenPyXL |
| Charts | Matplotlib, Seaborn |
| BI dashboard | Power BI Desktop |
| Data format | CSV |

## Project Architecture

Each pipeline stage is its own module with a single responsibility, orchestrated by `main.py`:

```
generate_dataset.py → data_validation.py → data_cleaning.py → data_analysis.py → visualization.py → report_generation.py
```

## Folder Structure

```
Automated-Data-Cleaning-Reporting/
│
├── data/
│   ├── raw/
│   │   └── raw_sales_data.csv          # messy source data
│   └── processed/
│       ├── cleaned_sales_data.csv      # cleaned output
│       └── powerbi_sales_data.csv      # Power BI-ready export
│
├── reports/
│   └── automated_report.xlsx           # 7-sheet Excel report
│
├── visualizations/
│   ├── monthly_sales.png
│   ├── category_sales.png
│   ├── top_products.png
│   ├── regional_sales.png
│   ├── payment_method.png
│   ├── order_status.png
│   ├── monthly_order_count.png
│   └── customer_sales_distribution.png
│
├── scripts/
│   ├── config.py                       # paths, constants, logger
│   ├── generate_dataset.py             # creates the raw dataset (run once)
│   ├── data_validation.py
│   ├── data_cleaning.py
│   ├── data_analysis.py
│   ├── visualization.py
│   └── report_generation.py
│
├── logs/
│   └── project.log
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

```bash
git clone <your-repo-url>
cd Automated-Data-Cleaning-Reporting
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## How to Run

1. **Generate the raw dataset** (only needed once, or to regenerate fresh sample data):
   ```bash
   python scripts/generate_dataset.py
   ```
2. **Run the full pipeline**:
   ```bash
   python main.py
   ```

That single command validates, cleans, analyzes, charts, and reports — and prints a completion summary with the key numbers.

## Data-Cleaning Techniques Used

| Issue | Technique | Why |
|---|---|---|
| Missing `Age` | Median imputation | Robust to outliers |
| Missing `Discount` | Median imputation | Blank ≠ zero; reflects unrecorded value |
| Missing `Gender` | Mode imputation | Best single-category guess |
| Missing `Customer_Name` | Filled with `"Unknown"` | Preserves the transaction record |
| Duplicate rows | `drop_duplicates()` | Exact duplicates add no information |
| Inconsistent text (`"electronics"`, `"ELECTRONICS"`) | Trim + case mapping to canonical values | One consistent label per category |
| Invalid/malformed dates | Parsed with `pd.to_datetime(errors="coerce")`; unparseable rows dropped | A sale with no valid date can't be placed in any time-based KPI |
| `Quantity <= 0` | Rows removed | Not a real transaction |
| Negative `Unit_Price` | Absolute value | Likely a sign-entry error, not bad data |
| `Discount` outside 0–100 | Clipped to range | Order is still legitimate, just mis-keyed |
| `Sales` ≠ `Quantity × Unit_Price × (1 − Discount/100)` | Recalculated from the formula | Single source of truth for revenue |

Every step is logged with counts, so the before/after impact is fully auditable.

## Key Business KPIs

- Total Revenue
- Total Orders
- Total Quantity Sold
- Average Order Value
- Average Discount
- Number of Customers / Products
- Repeat Customers

Plus breakdowns by product, category, customer, state/city/region, and month/quarter/year.

## Excel Report

`reports/automated_report.xlsx` contains:

1. **Executive Summary** — headline KPIs
2. **Data Quality** — before/after cleaning comparison with conditional formatting
3. **Monthly Analysis** — orders, quantity, revenue, AOV, growth % per month
4. **Product Analysis** — every product ranked by revenue
5. **Category Analysis** — category and sub-category rollups
6. **Regional Analysis** — region and state rollups
7. **Cleaned Data** — the full cleaned dataset with filters and frozen headers

## Power BI Dashboard

Import `data/processed/powerbi_sales_data.csv` into Power BI Desktop and build:

**KPI Cards:** Total Revenue, Total Orders, Total Customers, Average Order Value, Total Quantity

**Charts:** Monthly Revenue Trend (line), Revenue by Category (bar), Top 10 Products (bar), Revenue by Region (map/bar), Payment Method Distribution (donut), Order Status (bar), Customer Analysis (scatter/table)

**Slicers:** Order_Date, Category, Region, State, Gender, Payment_Method, Order_Status

Full step-by-step build instructions are provided separately — see the walkthrough in the project chat/documentation.

## Key Business Insights

*(Fill this in once you've explored your own report — a few example prompts:)*
- Which category or product line drives the most revenue vs. the most volume?
- Are there seasonal spikes in specific months or quarters?
- What share of customers are repeat buyers, and how much revenue do they contribute?
- Which region under-performs relative to its order count?

## Future Improvements

- Schedule `main.py` to run automatically (cron / Task Scheduler) for recurring data drops
- Add unit tests for each cleaning rule
- Add outlier detection (e.g., IQR-based) for `Sales`
- Publish the Power BI report to the Power BI Service for live sharing
- Add a simple Streamlit front-end for non-technical stakeholders

## Screenshots

*(Add screenshots of the Excel report sheets and the Power BI dashboard here before publishing to GitHub.)*

```
visualizations/monthly_sales.png
visualizations/category_sales.png
reports/automated_report.xlsx (Executive Summary sheet)
```
