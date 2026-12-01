from pathlib import Path
import sys
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
from utils.validation import validate_invoices

source = PROJECT / "output" / "invoice_extraction_results.csv"
target = PROJECT / "output" / "invoice_validated_results.csv"
if not source.exists():
    raise FileNotFoundError(f"Run LLM extraction before validation: {source}")
results = pd.read_csv(source, keep_default_na=False)
validated = validate_invoices(results)
validated.to_csv(target, index=False, encoding="utf-8-sig")
print(f"Validated {len(validated)} invoices. Output: {target}")
print(validated["validation_status"].value_counts().to_dict())
