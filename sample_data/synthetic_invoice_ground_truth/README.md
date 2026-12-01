# Synthetic Invoice Dataset

18 entirely fictional, privacy-safe invoices for AI document extraction evaluation. Every company name, address, GSTIN, invoice number, and financial value is invented.

## Contents
- `input_documents/`: 18 samples: 6 selectable-text PDFs, 5 image-only scanned-style PDFs, 4 standalone invoice images, and 3 messy/incomplete examples.
- `ground_truth.csv` and `ground_truth.xlsx`: expected extraction values.

## Notes
- Currency is INR throughout. All non-messy documents have internally consistent subtotal + GST = total.
- Scanned-style PDFs intentionally contain a raster page only; text extraction will be unavailable and OCR is required.
- Messy examples deliberately include one or more missing/ambiguous fields (such as GSTIN or due date), skew, blur, and partial/obscured wording. Blank ground-truth values mean unavailable from the document.
- These examples are synthetic only and must not be used as tax, accounting, identity, or payment records.
