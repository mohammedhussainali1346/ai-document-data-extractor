"""Create a review-ready Excel workbook from Streamlit invoice records."""
from __future__ import annotations

from io import BytesIO

import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo


DISPLAY_COLUMNS = [
    "filename", "invoice_number", "invoice_date", "vendor_name", "customer_name",
    "subtotal", "gst", "total_amount", "currency", "extraction_method",
    "validation_status", "review_reason", "missing_fields", "date_check", "math_check",
]


def _safe_value(value):
    return "" if pd.isna(value) else value


def create_excel_workbook(records: list[dict]) -> bytes:
    """Return an Excel workbook for a Streamlit batch without external tools."""
    results = pd.DataFrame(records)
    columns = [column for column in DISPLAY_COLUMNS if column in results.columns]
    results = results.reindex(columns=columns)

    workbook = Workbook()
    summary = workbook.active
    summary.title = "Summary"
    summary["A1"] = "Invoice Extraction Summary"
    summary["A1"].font = Font(bold=True, size=16, color="FFFFFF")
    summary["A1"].fill = PatternFill("solid", fgColor="1F4E78")
    summary.merge_cells("A1:B1")
    summary.append(["Measure", "Value"])
    summary.append(["Invoices processed", len(results)])
    summary.append(["Validated OK", int(results.get("validation_status", pd.Series(dtype=str)).eq("OK").sum())])
    summary.append(["Needs Review", int(results.get("validation_status", pd.Series(dtype=str)).eq("Needs Review").sum())])
    for cell in summary[2]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
    summary.column_dimensions["A"].width = 24
    summary.column_dimensions["B"].width = 16

    sheet = workbook.create_sheet("Invoice Results")
    sheet.append(columns)
    for row in results.itertuples(index=False, name=None):
        sheet.append([_safe_value(value) for value in row])

    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
        cell.alignment = Alignment(horizontal="center", vertical="center")
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    if sheet.max_row > 1 and sheet.max_column > 0:
        table = Table(displayName="InvoiceResults", ref=sheet.dimensions)
        table.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium2", showFirstColumn=False, showLastColumn=False,
            showRowStripes=True, showColumnStripes=False,
        )
        sheet.add_table(table)

    for index, column in enumerate(columns, start=1):
        width = max(len(str(column)) + 2, 12)
        if column in {"vendor_name", "customer_name", "review_reason", "missing_fields"}:
            width = 36
        elif column == "filename":
            width = 32
        sheet.column_dimensions[get_column_letter(index)].width = min(width, 42)
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    sheet.sheet_view.showGridLines = False
    summary.sheet_view.showGridLines = False

    if "validation_status" in columns and sheet.max_row > 1:
        col = get_column_letter(columns.index("validation_status") + 1)
        cell_range = f"{col}2:{col}{sheet.max_row}"
        sheet.conditional_formatting.add(cell_range, CellIsRule(operator="equal", formula=['"OK"'], fill=PatternFill("solid", fgColor="C6EFCE")))
        sheet.conditional_formatting.add(cell_range, CellIsRule(operator="equal", formula=['"Needs Review"'], fill=PatternFill("solid", fgColor="FFC7CE")))

    stream = BytesIO()
    workbook.save(stream)
    return stream.getvalue()
