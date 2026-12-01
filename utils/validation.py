"""Validation rules for extracted invoice data."""
from __future__ import annotations
import math
import re
import pandas as pd

REQUIRED_FIELDS = ["invoice_number", "invoice_date", "vendor_name", "customer_name", "subtotal", "gst", "total_amount", "currency"]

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
    """Add transparent completeness and arithmetic checks to extraction results."""
    records = []
    for _, row in results.iterrows():
        record = row.to_dict()
        reasons = []
        missing = [field for field in REQUIRED_FIELDS if _is_blank(record.get(field))]
        if missing:
            reasons.append("Missing required field: " + ", ".join(missing))
        date_value = pd.to_datetime(record.get("invoice_date"), errors="coerce")
        date_check = "Pass" if not pd.isna(date_value) else "Fail"
        if date_check == "Fail":
            reasons.append("Invalid or missing invoice date")
        subtotal, gst, total = (_number(record.get(k)) for k in ("subtotal", "gst", "total_amount"))
        arithmetic_ok = all(v is not None for v in (subtotal, gst, total)) and math.isclose(subtotal + gst, total, abs_tol=0.01)
        math_check = "Pass" if arithmetic_ok else "Fail"
        if math_check == "Fail":
            reasons.append("Subtotal plus GST does not equal total")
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
