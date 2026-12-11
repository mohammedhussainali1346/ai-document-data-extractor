"""Regression checks for the Needs Review validation messages."""
from pathlib import Path
import sys

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from utils.validation import validate_invoices


def record(**updates):
    base = {
        "invoice_number": "RVT-2026-000",
        "invoice_date": "2026-12-10",
        "vendor_name": "Northstar Test Supplies Pvt Ltd",
        "customer_name": "Maple Ridge Labs",
        "subtotal": 1000.0,
        "gst": 180.0,
        "total_amount": 1180.0,
        "currency": "INR",
        "status": "success",
        "error": "",
    }
    base.update(updates)
    return base


def main() -> None:
    cases = pd.DataFrame([
        record(invoice_number=None),
        record(total_amount=None),
        record(total_amount=1250.0),
        record(invoice_date="32/13/2026"),
    ])
    checked = validate_invoices(cases)
    expectations = [
        ("Needs Review", "Missing required field: invoice_number", "Pass"),
        ("Needs Review", "Missing required field: total_amount", "Not checked"),
        ("Needs Review", "Arithmetic mismatch:", "Fail"),
        ("Needs Review", "Invalid invoice date", "Pass"),
    ]
    for index, (status, reason, math_check) in enumerate(expectations):
        row = checked.iloc[index]
        assert row["validation_status"] == status
        assert reason in row["review_reason"]
        assert row["math_check"] == math_check
    print("All 4 Needs Review validation cases passed.")


if __name__ == "__main__":
    main()
