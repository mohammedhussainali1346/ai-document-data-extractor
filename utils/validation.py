"""Validation rules for extracted invoice data."""
from __future__ import annotations
import math
import re
import pandas as pd

REQUIRED_FIELDS = ["invoice_number", "invoice_date", "vendor_name", "customer_name", "subtotal", "gst", "total_amount", "currency"]
AMOUNT_FIELDS = ("subtotal", "gst", "total_amount")

def _is_blank(value):
    return value is None or pd.isna(value) or str(value).strip() == ""

def _number(value):
    if _is_blank(value):
        return None
    try:
        return float(str(value).replace(",", "").replace("₹", "").strip())
    except (TypeError, ValueError):
        return None

def validate_invoices(results: pd.DataFrame) -> pd.DataFrame:
    """Add transparent completeness, date, and arithmetic checks to extraction results."""
    records = []
    for _, row in results.iterrows():
        record = row.to_dict()
        reasons = []
        missing = [field for field in REQUIRED_FIELDS if _is_blank(record.get(field))]
        if missing:
            reasons.append("Missing required field: " + ", ".join(missing))

        date_value = pd.to_datetime(record.get("invoice_date"), errors="coerce")
        date_check = "Pass" if not pd.isna(date_value) else "Fail"
        if date_check == "Fail" and not _is_blank(record.get("invoice_date")):
            reasons.append("Invalid invoice date: use a real calendar date")

        amounts = {field: _number(record.get(field)) for field in AMOUNT_FIELDS}
        invalid_amounts = [
            field for field, value in amounts.items()
            if not _is_blank(record.get(field)) and value is None
        ]
        if invalid_amounts:
            reasons.append("Invalid numeric value: " + ", ".join(invalid_amounts))

        subtotal, gst, total = (amounts[field] for field in AMOUNT_FIELDS)
        if any(value is None for value in (subtotal, gst, total)):
            math_check = "Not checked"
        elif math.isclose(subtotal + gst, total, abs_tol=0.01):
            math_check = "Pass"
        else:
            math_check = "Fail"
            expected_total = subtotal + gst
            difference = total - expected_total
            reasons.append(
                "Arithmetic mismatch: subtotal "
                f"{subtotal:.2f} + GST {gst:.2f} = expected total {expected_total:.2f}, "
                f"but extracted total is {total:.2f} (difference {difference:+.2f}). "
                "Check total_amount first, then confirm subtotal, GST, and scanned line items."
            )

        if record.get("status") != "success":
            error = str(record.get("error") or "Extraction did not complete successfully.").strip()
            reasons.append("Extraction status is not success: " + error)
        status = "OK" if record.get("status") == "success" and not reasons else "Needs Review"
        record.update({
            "validation_status": status,
            "missing_fields": ", ".join(missing),
            "date_check": date_check,
            "math_check": math_check,
            "review_reason": "; ".join(reasons),
        })
        records.append(record)
    return pd.DataFrame(records)
