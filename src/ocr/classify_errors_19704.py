import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    ROOT / "results" / "ocr_pilot" / "error_analysis_19704"
    / "errors_19704.csv"
)

OUTPUT_FILE = (
    ROOT / "results" / "ocr_pilot" / "error_analysis_19704"
    / "errors_19704_classified.csv"
)

SUMMARY_FILE = (
    ROOT / "results" / "ocr_pilot" / "error_analysis_19704"
    / "category_summary_19704.json"
)

# Keys correspond to the original CSV row numbers (1–58).
# These are preliminary interpretations, not visually validated labels.
CLASSIFICATIONS = {}

def assign(ids, category, interpretation, confidence="medium"):
    for error_id in ids:
        CLASSIFICATIONS[error_id] = {
            "category": category,
            "interpretation": interpretation,
            "confidence": confidence,
        }


assign(
    [1, 15, 18, 47, 48],
    "vowel_sign_confusion",
    "Bengali vowel sign or vowel representation changed",
)

assign(
    [4, 36, 39],
    "nasalisation_diacritic_loss",
    "Chandrabindu/nasalisation mark appears to be lost",
)

assign(
    [8, 12, 14, 27, 28, 34, 51],
    "conjunct_or_cluster_corruption",
    "Bengali consonant conjunct or cluster altered or partially lost",
    "low",
)

assign(
    [26, 38],
    "Bengali_consonant_substitution",
    "Bengali consonant or consonant sequence replaced by another",
)

assign(
    [3, 6, 20, 25, 33, 37, 44, 46, 58],
    "punctuation_or_symbol_confusion",
    "Punctuation mark or symbol recognised as a different character",
)

assign(
    [7, 9, 11, 13, 21, 22, 49, 50],
    "quotation_mark_error",
    "Quotation mark inserted or recognised as a different quote character",
)

assign(
    [2, 5, 10, 16, 19, 29, 35, 45, 57],
    "whitespace_insertion",
    "An additional whitespace character appears in the OCR output",
)

assign(
    [23, 24, 30, 31, 40, 41, 42, 52, 53, 54, 55, 56],
    "cross_script_corruption",
    "Bengali text changed to Latin characters or Latin characters inserted",
    "low",
)

assign(
    [17, 32, 43],
    "Bengali_text_component_deletion",
    "A Bengali character sequence appears to have been replaced by whitespace",
    "low",
)


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Input CSV not found: {INPUT_FILE}")

    with INPUT_FILE.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)
        rows = list(reader)
        original_columns = reader.fieldnames

    if len(rows) != 58:
        raise ValueError(
            f"Expected 58 alignment records, found {len(rows)}. "
            "Review the input before classifying."
        )

    if set(CLASSIFICATIONS) != set(range(1, 59)):
        raise ValueError("Classification mapping must cover IDs 1–58.")

    output_columns = [
        "error_id",
        *original_columns,
        "category",
        "interpretation",
        "confidence",
    ]

    category_counts = Counter()

    with OUTPUT_FILE.open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:
        writer = csv.DictWriter(file, fieldnames=output_columns)
        writer.writeheader()

        for error_id, row in enumerate(rows, start=1):
            label = CLASSIFICATIONS[error_id]

            classified_row = {
                "error_id": error_id,
                **row,
                **label,
            }

            writer.writerow(classified_row)
            category_counts[label["category"]] += 1

    summary = {
        "image_id": "19704",
        "total_alignment_records": len(rows),
        "classification_status": "preliminary_manual_classification",
        "category_counts": dict(sorted(category_counts.items())),
        "methodological_note": (
            "Counts represent alignment-edit records, not necessarily "
            "independent visual OCR corruption events. Adjacent records "
            "may belong to the same corrupted word or phrase. "
            "Visual validation is still required."
        ),
    }

    with SUMMARY_FILE.open("w", encoding="utf-8") as file:
        json.dump(summary, file, ensure_ascii=False, indent=4)

    print("Classification completed.")
    print(f"Input:   {INPUT_FILE}")
    print(f"Output:  {OUTPUT_FILE}")
    print(f"Summary: {SUMMARY_FILE}")
    print(f"\nTotal records: {len(rows)}")
    print("\nCategory counts:")

    for category, count in sorted(category_counts.items()):
        print(f"{category}: {count}")


if __name__ == "__main__":
    main()