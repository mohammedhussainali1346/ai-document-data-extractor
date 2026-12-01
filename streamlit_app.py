"""Interactive Streamlit app for invoice upload, extraction, validation, and export."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from utils.app_processing import PROJECT_ROOT, process_upload, save_batch

load_dotenv(PROJECT_ROOT / ".env")
NODE_EXE = Path(
    r"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\node\bin\node.exe"
)
EXPORTER = PROJECT_ROOT / "scripts" / "export_streamlit_batch.mjs"

st.set_page_config(page_title="Invoice Data Extractor", page_icon="📄", layout="wide")
st.title("Invoice Data Extractor")
st.caption(
    "Upload invoice PDFs or images, extract text, identify invoice fields with the LLM, validate the results, and export a workbook."
)

if "records" not in st.session_state:
    st.session_state.records = []
if "raw_text" not in st.session_state:
    st.session_state.raw_text = {}

with st.sidebar:
    st.header("Processing setup")
    api_key = st.text_input(
        "Groq API key", value=os.getenv("GROQ_API_KEY", ""), type="password"
    )
    st.caption(
        "The key is used only for this session when entered here. You can instead add GROQ_API_KEY to .env."
    )
    if st.button("Clear current batch"):
        st.session_state.records = []
        st.session_state.raw_text = {}
        st.rerun()

uploads = st.file_uploader(
    "Upload invoices", type=["pdf", "jpg", "jpeg", "png"], accept_multiple_files=True
)
if st.button("Extract invoice data", type="primary", disabled=not uploads):
    if not api_key:
        st.error("Enter a Groq API key or add GROQ_API_KEY to .env before processing.")
    else:
        progress = st.progress(0, text="Preparing files")
        records = []
        for index, uploaded in enumerate(uploads, start=1):
            try:
                progress.progress(
                    (index - 1) / len(uploads), text=f"Processing {uploaded.name}"
                )
                record, text = process_upload(
                    uploaded.name, uploaded.getvalue(), api_key
                )
                records.append(record)
                st.session_state.raw_text[record["filename"]] = text
            except Exception as error:
                records.append(
                    {
                        "filename": uploaded.name,
                        "status": "failed",
                        "validation_status": "Needs Review",
                        "review_reason": str(error),
                        "error": str(error),
                    }
                )
        st.session_state.records = records
        save_batch(records)
        progress.progress(1.0, text="Processing complete")

if not st.session_state.records:
    st.info("Upload one or more invoices and select Extract invoice data.")
    st.stop()

results = pd.DataFrame(st.session_state.records)
total = len(results)
ok_count = int(results.get("validation_status", pd.Series(dtype=str)).eq("OK").sum())
first, second, third = st.columns(3)
first.metric("Invoices processed", total)
second.metric("Validated OK", ok_count)
third.metric("Needs review", total - ok_count)

st.subheader("Extracted invoice data")
columns = [
    column
    for column in [
        "filename",
        "invoice_number",
        "invoice_date",
        "vendor_name",
        "customer_name",
        "subtotal",
        "gst",
        "total_amount",
        "currency",
        "extraction_method",
        "validation_status",
        "review_reason",
    ]
    if column in results.columns
]
st.dataframe(results[columns], use_container_width=True, hide_index=True)
st.download_button(
    "Download current batch as CSV",
    results.to_csv(index=False).encode("utf-8-sig"),
    "invoice_extraction_results.csv",
    "text/csv",
)

if st.button("Create Excel workbook"):
    if not NODE_EXE.exists() or not EXPORTER.exists():
        st.error("Excel export setup is unavailable. Check the project installation.")
    else:
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "batch.json"
            destination = Path(directory) / "Invoice_Extraction_Output.xlsx"
            source.write_text(
                json.dumps(st.session_state.records, ensure_ascii=False),
                encoding="utf-8",
            )
            completed = subprocess.run(
                [str(NODE_EXE), str(EXPORTER), str(source), str(destination)],
                capture_output=True,
                text=True,
            )
            if completed.returncode != 0:
                st.error(completed.stderr or completed.stdout)
            else:
                st.download_button(
                    "Download Excel workbook",
                    destination.read_bytes(),
                    destination.name,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )

with st.expander("View extracted text"):
    for filename, text in st.session_state.raw_text.items():
        st.markdown(f"**{filename}**")
        st.code(text[:5000])
