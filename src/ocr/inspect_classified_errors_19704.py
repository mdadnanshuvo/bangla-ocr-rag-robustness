import csv
from pathlib import Path

file_path = (
    Path("results/ocr_pilot/error_analysis_19704")
    / "errors_19704_classified.csv"
)

with file_path.open(
    "r", encoding="utf-8-sig", newline=""
) as file:

    reader = csv.DictReader(file)

    print("\nALL 58 CLASSIFIED ALIGNMENT RECORDS\n")
    print("-" * 115)

    for row in reader:
        error_id = row["error_id"]
        operation = row["operation"]
        reference = row["reference"]
        ocr = row["ocr"]
        category = row["category"]

        print(
            f"{error_id:>2} | "
            f"{operation:<12} | "
            f"REF: {reference!r:<12} | "
            f"OCR: {ocr!r:<12} | "
            f"{category}"
        )

    print("-" * 115)