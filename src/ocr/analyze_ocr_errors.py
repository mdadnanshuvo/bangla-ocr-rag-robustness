
import csv
import json
import re
import unicodedata
from pathlib import Path

import regex


OCR_PATH = Path("results/ocr_pilot/19704_raw.txt")
REFERENCE_PATH = Path("data/ground_truth/19704_reference.txt")
OUTPUT_DIR = Path("results/ocr_pilot/error_analysis_19704")

CONTEXT_SIZE = 8


def read_normalized(path: Path) -> str:
    text = path.read_text(encoding="utf-8-sig")
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def align_sequences(reference, hypothesis):
    """Minimum-edit alignment using grapheme-cluster Levenshtein distance."""

    rows = len(reference) + 1
    cols = len(hypothesis) + 1

    dp = [[0] * cols for _ in range(rows)]

    for i in range(rows):
        dp[i][0] = i

    for j in range(cols):
        dp[0][j] = j

    for i in range(1, rows):
        for j in range(1, cols):
            cost = 0 if reference[i - 1] == hypothesis[j - 1] else 1

            dp[i][j] = min(
                dp[i - 1][j - 1] + cost,  # Match or substitution
                dp[i - 1][j] + 1,        # Deletion
                dp[i][j - 1] + 1,        # Insertion
            )

    # Backtrack to recover the alignment.
    i = len(reference)
    j = len(hypothesis)
    operations = []

    while i > 0 or j > 0:

        if (
            i > 0
            and j > 0
            and reference[i - 1] == hypothesis[j - 1]
            and dp[i][j] == dp[i - 1][j - 1]
        ):
            operations.append({
                "operation": "match",
                "reference": reference[i - 1],
                "ocr": hypothesis[j - 1],
                "ref_index": i - 1,
                "ocr_index": j - 1,
            })
            i -= 1
            j -= 1

        elif (
            i > 0
            and j > 0
            and dp[i][j] == dp[i - 1][j - 1] + 1
        ):
            operations.append({
                "operation": "substitution",
                "reference": reference[i - 1],
                "ocr": hypothesis[j - 1],
                "ref_index": i - 1,
                "ocr_index": j - 1,
            })
            i -= 1
            j -= 1

        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            operations.append({
                "operation": "deletion",
                "reference": reference[i - 1],
                "ocr": "",
                "ref_index": i - 1,
                "ocr_index": j,
            })
            i -= 1

        else:
            operations.append({
                "operation": "insertion",
                "reference": "",
                "ocr": hypothesis[j - 1],
                "ref_index": i,
                "ocr_index": j - 1,
            })
            j -= 1

    operations.reverse()
    return operations, dp[-1][-1]


def add_context(operation, reference, hypothesis):
    ri = operation["ref_index"]
    oi = operation["ocr_index"]

    operation["reference_context"] = "".join(
        reference[max(0, ri - CONTEXT_SIZE):ri + CONTEXT_SIZE + 1]
    )

    operation["ocr_context"] = "".join(
        hypothesis[max(0, oi - CONTEXT_SIZE):oi + CONTEXT_SIZE + 1]
    )

    return operation


def main():
    if not OCR_PATH.is_file():
        raise FileNotFoundError(OCR_PATH)

    if not REFERENCE_PATH.is_file():
        raise FileNotFoundError(REFERENCE_PATH)

    reference_text = read_normalized(REFERENCE_PATH)
    ocr_text = read_normalized(OCR_PATH)

    reference = regex.findall(r"\X", reference_text)
    hypothesis = regex.findall(r"\X", ocr_text)

    operations, edit_distance = align_sequences(
        reference,
        hypothesis,
    )

    errors = [
        add_context(dict(op), reference, hypothesis)
        for op in operations
        if op["operation"] != "match"
    ]

    counts = {
        "substitution": sum(
            op["operation"] == "substitution" for op in errors
        ),
        "deletion": sum(
            op["operation"] == "deletion" for op in errors
        ),
        "insertion": sum(
            op["operation"] == "insertion" for op in errors
        ),
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    report = {
        "experiment_id": "19704",
        "unit": "Unicode extended grapheme cluster",
        "normalization": "NFC + collapsed whitespace",
        "reference_graphemes": len(reference),
        "ocr_graphemes": len(hypothesis),
        "edit_distance": edit_distance,
        "error_counts": counts,
        "total_errors": len(errors),
        "errors": errors,
    }

    json_path = OUTPUT_DIR / "alignment_19704.json"

    json_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=4),
        encoding="utf-8",
    )

    csv_path = OUTPUT_DIR / "errors_19704.csv"

    fields = [
        "operation",
        "reference",
        "ocr",
        "ref_index",
        "ocr_index",
        "reference_context",
        "ocr_context",
    ]

    with csv_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(errors)

    print("\nGrapheme-level error analysis completed.")
    print("=" * 45)
    print("Reference graphemes:", len(reference))
    print("OCR graphemes:", len(hypothesis))
    print("Edit distance:", edit_distance)
    print("Substitutions:", counts["substitution"])
    print("Deletions:", counts["deletion"])
    print("Insertions:", counts["insertion"])
    print("Total errors:", len(errors))
    print("=" * 45)
    print("JSON:", json_path)
    print("CSV:", csv_path)


if __name__ == "__main__":
    main()
