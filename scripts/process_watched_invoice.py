"""Process one new folder-watcher invoice without rerunning accuracy evaluation."""
from __future__ import annotations

from pathlib import Path
import os
import sys

import pandas as pd
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
from utils.app_processing import OUTPUT_DIR, process_source  # noqa: E402
from utils.excel_export import create_excel_workbook  # noqa: E402


def _record_frame(record: dict) -> pd.DataFrame:
    """Create a CSV-safe one-row frame without all-NA columns."""
    frame = pd.DataFrame([record]).astype(object)
    return frame.where(frame.notna(), "")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python scripts/process_watched_invoice.py <invoice_path>")
    source = Path(sys.argv[1]).resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    load_dotenv(PROJECT_ROOT / ".env")
    record, _ = process_source(source, os.getenv("GROQ_API_KEY", ""))

    validated_path = OUTPUT_DIR / "invoice_validated_results.csv"
    existing = pd.read_csv(validated_path, keep_default_na=False) if validated_path.exists() else pd.DataFrame()
    combined = pd.concat([existing, _record_frame(record)], ignore_index=True).drop_duplicates(subset="filename", keep="last")
    combined.to_csv(validated_path, index=False, encoding="utf-8-sig")

    result_path = OUTPUT_DIR / "invoice_extraction_results.csv"
    columns = ["filename", "invoice_number", "invoice_date", "vendor_name", "customer_name", "subtotal", "gst", "total_amount", "currency", "status", "error"]
    result_record = {key: record.get(key, "") for key in columns}
    old_results = pd.read_csv(result_path, keep_default_na=False) if result_path.exists() else pd.DataFrame(columns=columns)
    all_results = pd.concat([old_results, _record_frame(result_record)], ignore_index=True).drop_duplicates(subset="filename", keep="last")
    all_results.to_csv(result_path, index=False, encoding="utf-8-sig")

    workbook_path = OUTPUT_DIR / "Invoice_Extraction_Output.xlsx"
    workbook_path.write_bytes(create_excel_workbook(combined.to_dict(orient="records")))
    print(f"Processed and exported: {source.name}")


if __name__ == "__main__":
    main()
