# AI Document Data Extractor

This project reads invoice PDFs and images, extracts raw text, uses an LLM to identify key invoice fields, validates the result, and exports a review-ready Excel workbook.

## What the project processes

The input_documents folder contains 18 fictional invoices: digital PDFs, scanned PDFs, JPG/PNG images, and deliberately messy examples. The dataset contains no real personal or company data. The matching reference values are stored separately in sample_data/synthetic_invoice_ground_truth.

## Live Demo

🚀 **Try the AI Document Data Extractor online:** [AI Document Data Extractor](https://ai-document-data-extractor.streamlit.app/)

The application is deployed on Streamlit Community Cloud. Upload supported documents and extract structured information automatically using AI.

## Setup

1. Use the Anaconda Python environment used by Jupyter Notebook.
2. Install packages with python -m pip install -r requirements.txt.
3. Create a local .env file from .env.example and add your Groq API key. Do not commit .env.
4. Confirm Tesseract and Poppler are installed and available at the paths in config.py. Update only those paths if your Windows installation differs.

## Notebook workflow

1. 01_Document_Text_Extraction.ipynb - PDF and image text extraction.
2. 02_LLM_Extraction.ipynb - structured invoice field extraction and accuracy evaluation.
3. 03_Data_Validation.ipynb - validation rules and OK / Needs Review status.
4. 04_Excel_Export.ipynb - final Excel workbook export.
5. 05_Final_Testing.ipynb - final pipeline checks and summary.

## Task 3 flow

~~~mermaid
flowchart TD
    A[Invoice added to input_documents] --> B{File type}
    B -->|Digital PDF| C[pdfplumber extracts embedded text]
    B -->|Scanned PDF| D[Poppler converts each page to an image]
    B -->|JPG or PNG| E[Tesseract OCR]
    C --> F{Useful text found?}
    F -->|Yes| G[Save raw text]
    F -->|No| D
    D --> E
    E --> G
    G --> H[LLM extracts invoice fields as structured data]
    H --> I[Validate required fields, date, and invoice arithmetic]
    I --> J{Checks pass?}
    J -->|Yes| K[Status OK]
    J -->|No| L[Status Needs Review]
    K --> M[CSV, Excel workbook, and Streamlit dashboard]
    L --> M
    N[Folder watcher] -. detects new files .-> A
~~~

## Optional automation

Start the folder watcher with python scripts/watch_input_folder.py. It detects newly copied PDF, JPG, and PNG invoices in input_documents and runs the complete notebook pipeline. Open the dashboard with streamlit run streamlit_app.py to review results and download the final Excel workbook.

## Outputs

- output/extracted_text/ - one raw-text file per invoice.
- output/invoice_extraction_results.csv - LLM extraction results.
- output/invoice_validated_results.csv - results with validation checks and review status.
- output/Invoice_Extraction_Output.xlsx - review-ready final workbook.
- output/*accuracy*.csv - field-level accuracy reports for the synthetic dataset.

## Validation rules

Each record is checked for required fields, a valid invoice date, successful extraction, and whether subtotal plus GST equals total amount within 0.01. Any failed check produces Needs Review and a reason.

When an arithmetic check fails, the review reason shows the extracted subtotal, GST, expected total, extracted total, and difference. It asks the reviewer to check the total first, then confirm subtotal, GST, and any scanned line items.

## Review test invoices

`sample_data/review_test_cases/` contains four fictional invoices for testing the `Needs Review` workflow. They are intentionally separate from `input_documents`, so they do not affect the official 18-invoice accuracy report. Upload them individually through Streamlit to test missing fields, an invalid date, and an arithmetic mismatch.

## Run order

Run the notebooks in the listed order, or run .\scripts\run_pipeline.ps1 from PowerShell for the complete notebook workflow. The LLM notebook requires an active Groq API key.

## Streamlit application

Run streamlit run streamlit_app.py. Upload PDF, JPG, or PNG invoices, provide a Groq API key through the local .env file or the sidebar, then select Extract invoice data. The app performs text extraction, LLM field extraction, validation, and CSV or Excel export.

# Streamlit Community Cloud deployment

The deployed app needs two Linux system tools for OCR:

- `tesseract-ocr` for image and scanned-invoice text recognition
- `poppler-utils` for converting scanned PDF pages to images

They are listed in `packages.txt` and Streamlit Community Cloud installs them during deployment. No Windows path is required in the cloud environment.

For local Windows use, install Tesseract and Poppler, then either keep the default paths or set `TESSERACT_PATH` and `POPLER_PATH` in `.env`.

