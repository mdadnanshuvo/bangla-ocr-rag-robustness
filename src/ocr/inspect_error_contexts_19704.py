import csv
from pathlib import Path

input_file = (
    Path("results/ocr_pilot/error_analysis_19704")
    / "errors_19704_classified.csv"
)

with input_file.open(
    "r", encoding="utf-8-sig", newline=""
) as file:
    reader = csv.DictReader(file)

    for row in reader:
        print(f"\n{'=' * 90}")
        print(f"ERROR ID: {row['error_id']}")
        print(f"OPERATION: {row['operation']}")
        print(f"REFERENCE: {row['reference']!r}")
        print(f"OCR:       {row['ocr']!r}")
        print(f"CATEGORY:  {row['category']}")
        print(f"REF CONTEXT: {row['reference_context']}")
        print(f"OCR CONTEXT: {row['ocr_context']}")