"""Generate isolated fictional invoices for Needs Review demonstrations."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "sample_data" / "review_test_cases"


def font(size: int, bold: bool = False):
    face = "arialbd.ttf" if bold else "arial.ttf"
    try:
        return ImageFont.truetype(face, size)
    except OSError:
        return ImageFont.load_default()


def make_invoice(filename: str, title: str, lines: list[str]) -> None:
    image = Image.new("RGB", (1500, 1900), "white")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1500, 210), fill="#123B63")
    draw.text((90, 58), "NORTHSTAR TEST SUPPLIES", fill="white", font=font(48, True))
    draw.text((90, 134), title, fill="#DCEBFA", font=font(26))
    y = 330
    for line in lines:
        is_label = line.endswith(":")
        draw.text((120, y), line, fill="#161616", font=font(34, is_label))
        y += 82
    draw.line((120, y + 20, 1380, y + 20), fill="#A8B8C8", width=3)
    draw.text((120, y + 70), "Fictional test invoice for validation demonstration only.", fill="#5A6978", font=font(24))
    image.save(OUTPUT_DIR / filename)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    base = [
        "Vendor: Northstar Test Supplies Pvt Ltd",
        "Bill To: Maple Ridge Labs",
        "Currency: INR",
        "Item: Software support services",
    ]
    make_invoice(
        "01_missing_invoice_number.png",
        "INVOICE",
        base + ["Date: 2026-12-10", "Subtotal: 1000.00", "GST: 180.00", "Total: 1180.00"],
    )
    make_invoice(
        "02_missing_total_amount.png",
        "INVOICE",
        ["Invoice Number: RVT-2026-002", "Date: 2026-12-10"] + base + ["Subtotal: 2500.00", "GST: 450.00"],
    )
    make_invoice(
        "03_arithmetic_mismatch_total.png",
        "INVOICE",
        ["Invoice Number: RVT-2026-003", "Date: 2026-12-10"] + base + ["Subtotal: 1000.00", "GST: 180.00", "Total: 1250.00"],
    )
    make_invoice(
        "04_invalid_date.png",
        "INVOICE",
        ["Invoice Number: RVT-2026-004", "Date: 32/13/2026"] + base + ["Subtotal: 1800.00", "GST: 324.00", "Total: 2124.00"],
    )
    print(f"Created {len(list(OUTPUT_DIR.glob('*.png')))} review test invoices in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
