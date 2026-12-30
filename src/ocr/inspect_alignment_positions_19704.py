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

    print(
        f"{'ID':>3} | {'OPERATION':<12} | "
        f"{'REF IDX':>7} | {'OCR IDX':>7} | "
        f"{'REFERENCE':<12} | {'OCR':<12}"
    )
    print("-" * 85)

    for row in reader:
        print(
            f"{row['error_id']:>3} | "
            f"{row['operation']:<12} | "
            f"{row['ref_index']:>7} | "
            f"{row['ocr_index']:>7} | "
            f"{row['reference']!r:<12} | "
            f"{row['ocr']!r:<12}"
        )