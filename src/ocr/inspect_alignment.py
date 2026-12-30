
import csv
import unicodedata
from pathlib import Path

csv_path = Path(
    "results/ocr_pilot/error_analysis_19704/errors_19704.csv"
)

if not csv_path.is_file():
    raise FileNotFoundError(csv_path)

with csv_path.open(
    encoding="utf-8-sig",
    newline=""
) as file:
    rows = list(csv.DictReader(file))

for index, row in enumerate(rows, start=1):
    print(f"\n{'=' * 50}")
    print(f"ERROR {index}: {row['operation']}")

    for field in ("reference", "ocr"):
        value = row[field]

        print(f"\n{field.upper()}: {value!r}")

        if not value:
            print("  Empty field")
            continue

        for character in value:
            codepoint = ord(character)
            unicode_name = unicodedata.name(
                character,
                "UNKNOWN"
            )

            print(
                f"  U+{codepoint:04X} | {unicode_name}"
            )

    print("\nREFERENCE CONTEXT:")
    print(row["reference_context"])

    print("\nOCR CONTEXT:")
    print(row["ocr_context"])

print(f"\nInspected {min(20, len(rows))} errors.")
