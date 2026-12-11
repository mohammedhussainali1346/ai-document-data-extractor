# Needs Review demonstration invoices

These four fictional invoices test the validation workflow. They belong in `sample_data/review_test_cases/`, not in `input_documents/`, so the official 18-invoice accuracy report is unchanged.

| File | Expected result |
| --- | --- |
| `01_missing_invoice_number.png` | Needs Review: missing `invoice_number` |
| `02_missing_total_amount.png` | Needs Review: missing `total_amount`; arithmetic not checked |
| `03_arithmetic_mismatch_total.png` | Needs Review: expected total is 1180.00 but extracted total is 1250.00 |
| `04_invalid_date.png` | Needs Review: invalid invoice date |

Use the Streamlit uploader to process one file at a time. The detailed `review_reason` identifies the failed check and describes what to check first.
