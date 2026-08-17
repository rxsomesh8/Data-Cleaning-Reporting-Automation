"""
report_generation.py
---------------------
Builds reports/automated_report.xlsx using openpyxl: 7 sheets with
headers, currency/number formatting, column widths, freeze panes,
autofilters, and conditional formatting.
"""

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from config import REPORT_FILE, get_logger

logger = get_logger("report_generation")

# ----------------------------------------------------------------------
# Shared styling constants
# ----------------------------------------------------------------------
HEADER_FILL = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
TITLE_FONT = Font(bold=True, size=16, color="1F4E78")
SUBTITLE_FONT = Font(italic=True, size=10, color="666666")
KPI_LABEL_FONT = Font(bold=True, size=11)
KPI_VALUE_FONT = Font(bold=True, size=14, color="1F4E78")
THIN_BORDER = Border(*(Side(style="thin", color="CCCCCC"),) * 4)
CURRENCY_FMT = '"₹"#,##0.00'
NUMBER_FMT = "#,##0"
PERCENT_FMT = "0.00%"


def _style_header_row(ws: Worksheet, row: int, n_cols: int):
    for col in range(1, n_cols + 1):
        cell = ws.cell(row=row, column=col)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = THIN_BORDER


def _autosize_columns(ws: Worksheet, df: pd.DataFrame, start_col: int = 1):
    for i, col in enumerate(df.columns, start=start_col):
        if len(df):
            content_len = df[col].map(lambda v: len(str(v))).max()
        else:
            content_len = 0
        max_len = max(content_len, len(str(col)))
        ws.column_dimensions[get_column_letter(i)].width = min(max_len + 4, 40)


def _write_dataframe(ws: Worksheet, df: pd.DataFrame, start_row: int = 1,
                      currency_cols=None, number_cols=None, freeze=True, autofilter=True):
    currency_cols = currency_cols or []
    number_cols = number_cols or []

    for j, col_name in enumerate(df.columns, start=1):
        ws.cell(row=start_row, column=j, value=col_name)
    _style_header_row(ws, start_row, len(df.columns))

    for i, (_, row) in enumerate(df.iterrows(), start=start_row + 1):
        for j, col_name in enumerate(df.columns, start=1):
            cell = ws.cell(row=i, column=j, value=row[col_name])
            cell.border = THIN_BORDER
            if col_name in currency_cols:
                cell.number_format = CURRENCY_FMT
            elif col_name in number_cols:
                cell.number_format = NUMBER_FMT

    _autosize_columns(ws, df)

    if freeze:
        ws.freeze_panes = ws.cell(row=start_row + 1, column=1)
    if autofilter:
        last_col_letter = get_column_letter(len(df.columns))
        ws.auto_filter.ref = f"A{start_row}:{last_col_letter}{start_row}"

    return start_row + len(df) + 1  # next free row


def _sheet_title(ws: Worksheet, text: str, subtitle: str = None):
    ws["A1"] = text
    ws["A1"].font = TITLE_FONT
    if subtitle:
        ws["A2"] = subtitle
        ws["A2"].font = SUBTITLE_FONT


# ----------------------------------------------------------------------
# Sheet builders
# ----------------------------------------------------------------------
def build_executive_summary(wb: Workbook, kpis: dict):
    ws = wb.active
    ws.title = "Executive Summary"
    _sheet_title(ws, "Executive Summary", "Automated Data Cleaning & Reporting System")

    labels_values = [
        ("Total Revenue", kpis["Total Revenue"], CURRENCY_FMT),
        ("Total Orders", kpis["Total Orders"], NUMBER_FMT),
        ("Total Customers", kpis["Number of Customers"], NUMBER_FMT),
        ("Total Quantity Sold", kpis["Total Quantity Sold"], NUMBER_FMT),
        ("Average Order Value", kpis["Average Order Value"], CURRENCY_FMT),
        ("Average Discount (%)", kpis["Average Discount"], "0.00"),
        ("Number of Products", kpis["Number of Products"], NUMBER_FMT),
        ("Repeat Customers", kpis["Repeat Customers"], NUMBER_FMT),
    ]

    row = 4
    for label, value, fmt in labels_values:
        ws.cell(row=row, column=1, value=label).font = KPI_LABEL_FONT
        vcell = ws.cell(row=row, column=2, value=value)
        vcell.font = KPI_VALUE_FONT
        vcell.number_format = fmt
        ws.cell(row=row, column=1).border = THIN_BORDER
        vcell.border = THIN_BORDER
        row += 1

    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 22
    logger.info("Executive Summary sheet built.")


def build_data_quality_sheet(wb: Workbook, before: dict, after: dict):
    ws = wb.create_sheet("Data Quality")
    _sheet_title(ws, "Data Quality Report", "Before vs After Cleaning Comparison")

    metrics = [
        ("Total Rows", "total_rows"),
        ("Total Columns", "total_columns"),
        ("Missing Values (total cells)", "missing_values_total"),
        ("Duplicate Rows", "duplicate_rows"),
        ("Invalid Dates", "invalid_dates"),
        ("Invalid Quantity", "invalid_quantity"),
        ("Invalid Unit Price", "invalid_unit_price"),
        ("Invalid Discount", "invalid_discount"),
        ("Invalid Sales", "invalid_sales"),
    ]

    headers = ["Metric", "Before Cleaning", "After Cleaning", "Change"]
    for j, h in enumerate(headers, start=1):
        ws.cell(row=4, column=j, value=h)
    _style_header_row(ws, 4, len(headers))

    row = 5
    for label, key in metrics:
        before_val = before.get(key, "N/A")
        after_val = after.get(key, "N/A")
        change = (before_val - after_val) if isinstance(before_val, (int, float)) and isinstance(after_val, (int, float)) else "N/A"

        ws.cell(row=row, column=1, value=label).border = THIN_BORDER
        ws.cell(row=row, column=2, value=before_val).border = THIN_BORDER
        ws.cell(row=row, column=3, value=after_val).border = THIN_BORDER
        ws.cell(row=row, column=4, value=change).border = THIN_BORDER
        row += 1

    removed_row = row + 1
    ws.cell(row=removed_row, column=1, value="Records Removed During Cleaning").font = KPI_LABEL_FONT
    ws.cell(row=removed_row, column=2, value=before["total_rows"] - after["total_rows"]).font = KPI_VALUE_FONT

    for col, width in zip("ABCD", [32, 16, 16, 12]):
        ws.column_dimensions[col].width = width

    # Conditional formatting: highlight where "Before" values are high (red) vs low (green)
    rng = f"B5:B{row - 1}"
    ws.conditional_formatting.add(
        rng,
        ColorScaleRule(start_type="min", start_color="63BE7B",
                        end_type="max", end_color="F8696B"),
    )
    logger.info("Data Quality sheet built.")


def build_monthly_analysis(wb: Workbook, monthly_df: pd.DataFrame):
    ws = wb.create_sheet("Monthly Analysis")
    _sheet_title(ws, "Monthly Analysis")
    cols = ["Year", "Month_Name", "Orders", "Quantity", "Revenue", "Average_Order_Value", "Monthly_Growth_%"]
    df = monthly_df[cols].rename(columns={"Month_Name": "Month"})
    _write_dataframe(ws, df, start_row=3, currency_cols=["Revenue", "Average_Order_Value"],
                      number_cols=["Orders", "Quantity"])
    logger.info("Monthly Analysis sheet built.")


def build_product_analysis(wb: Workbook, product_df: pd.DataFrame):
    ws = wb.create_sheet("Product Analysis")
    _sheet_title(ws, "Product Analysis")
    cols = ["Rank", "Product_Name", "Category", "Quantity", "Revenue"]
    df = product_df[cols].sort_values("Rank")
    _write_dataframe(ws, df, start_row=3, currency_cols=["Revenue"], number_cols=["Quantity", "Rank"])
    logger.info("Product Analysis sheet built.")


def build_category_analysis(wb: Workbook, by_category: pd.DataFrame, by_subcategory: pd.DataFrame):
    ws = wb.create_sheet("Category Analysis")
    _sheet_title(ws, "Category Analysis")
    next_row = _write_dataframe(ws, by_category, start_row=3, currency_cols=["Revenue"], number_cols=["Quantity"])

    ws.cell(row=next_row + 1, column=1, value="Sub-Category Breakdown").font = KPI_LABEL_FONT
    _write_dataframe(ws, by_subcategory, start_row=next_row + 3, currency_cols=["Revenue"], number_cols=["Quantity"], freeze=False)
    logger.info("Category Analysis sheet built.")


def build_regional_analysis(wb: Workbook, by_state: pd.DataFrame, by_region: pd.DataFrame):
    ws = wb.create_sheet("Regional Analysis")
    _sheet_title(ws, "Regional Analysis")
    next_row = _write_dataframe(ws, by_region, start_row=3, currency_cols=["Revenue"], number_cols=["Orders"])

    ws.cell(row=next_row + 1, column=1, value="State-Level Breakdown").font = KPI_LABEL_FONT
    _write_dataframe(ws, by_state, start_row=next_row + 3, currency_cols=["Revenue"], number_cols=["Orders"], freeze=False)
    logger.info("Regional Analysis sheet built.")


def build_cleaned_data_sheet(wb: Workbook, df: pd.DataFrame):
    ws = wb.create_sheet("Cleaned Data")
    export_df = df.drop(columns=["Year", "Month", "Quarter", "Day"], errors="ignore").copy()
    export_df["Order_Date"] = export_df["Order_Date"].dt.strftime("%Y-%m-%d")
    _write_dataframe(ws, export_df, start_row=1, currency_cols=["Unit_Price", "Sales"], number_cols=["Quantity", "Age"])
    logger.info(f"Cleaned Data sheet built ({len(export_df):,} rows).")


# ----------------------------------------------------------------------
# Orchestration
# ----------------------------------------------------------------------
def generate_excel_report(cleaned_df: pd.DataFrame, analysis: dict, quality_before: dict, quality_after: dict):
    logger.info("=== Excel report generation started ===")
    wb = Workbook()

    build_executive_summary(wb, analysis["kpis"])
    build_data_quality_sheet(wb, quality_before, quality_after)
    build_monthly_analysis(wb, analysis["time"]["monthly"])
    build_product_analysis(wb, analysis["product"]["all_products"])
    build_category_analysis(wb, analysis["product"]["by_category"], analysis["product"]["by_subcategory"])
    build_regional_analysis(wb, analysis["geo"]["by_state"], analysis["geo"]["by_region"])
    build_cleaned_data_sheet(wb, cleaned_df)

    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    try:
        wb.save(REPORT_FILE)
    except PermissionError as exc:
        logger.error(f"Could not write Excel report (is it open elsewhere?): {exc}")
        raise
    except OSError as exc:
        logger.error(f"File-writing error while saving Excel report: {exc}")
        raise

    logger.info(f"=== Excel report generation finished: {REPORT_FILE} ===")
