"""Process one new folder-watcher invoice without rerunning accuracy evaluation."""
from __future__ import annotations

from pathlib import Path
import os
import subprocess
import sys

import pandas as pd
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
from utils.app_processing import OUTPUT_DIR, process_source  # noqa: E402

NODE_EXE = Path(r"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\node\bin\node.exe")
EXPORTER = PROJECT_ROOT / "scripts" / "build_excel_output.mjs"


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
    combined = pd.concat([existing, pd.DataFrame([record])], ignore_index=True).drop_duplicates(subset="filename", keep="last")
    combined.to_csv(validated_path, index=False, encoding="utf-8-sig")

    result_path = OUTPUT_DIR / "invoice_extraction_results.csv"
    columns = ["filename", "invoice_number", "invoice_date", "vendor_name", "customer_name", "subtotal", "gst", "total_amount", "currency", "status", "error"]
    result_record = {key: record.get(key, "") for key in columns}
    old_results = pd.read_csv(result_path, keep_default_na=False) if result_path.exists() else pd.DataFrame(columns=columns)
    all_results = pd.concat([old_results, pd.DataFrame([result_record])], ignore_index=True).drop_duplicates(subset="filename", keep="last")
    all_results.to_csv(result_path, index=False, encoding="utf-8-sig")

    completed = subprocess.run([str(NODE_EXE), str(EXPORTER)], cwd=PROJECT_ROOT, text=True)
    if completed.returncode != 0:
        raise RuntimeError("Excel workbook export failed.")
    print(f"Processed and exported: {source.name}")


if __name__ == "__main__":
    main()
