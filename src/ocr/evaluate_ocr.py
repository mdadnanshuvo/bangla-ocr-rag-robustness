import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

import regex


def read_text(path: Path) -> str:
    """Read a UTF-8 text file without modifying its contents."""
    return path.read_text(encoding="utf-8-sig")


def normalize_text(text: str) -> str:
    """
    Apply NFC Unicode normalization and collapse whitespace.
    Preserve spelling and punctuation.
    """
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def levenshtein_distance(reference, hypothesis) -> int:
    """Calculate Levenshtein edit distance using memory-efficient DP."""
    if len(reference) < len(hypothesis):
        reference, hypothesis = hypothesis, reference

    previous_row = list(range(len(hypothesis) + 1))

    for i, ref_item in enumerate(reference, start=1):
        current_row = [i]

        for j, hyp_item in enumerate(hypothesis, start=1):
            substitution = previous_row[j - 1] + (
                ref_item != hyp_item
            )
            insertion = current_row[j - 1] + 1
            deletion = previous_row[j] + 1

            current_row.append(
                min(substitution, insertion, deletion)
            )

        previous_row = current_row

    return previous_row[-1]


def calculate_metric(reference, hypothesis):
    """Return edit distance, reference length and error rate."""
    distance = levenshtein_distance(reference, hypothesis)
    reference_length = len(reference)

    error_rate = (
        distance / reference_length
        if reference_length > 0
        else None
    )

    return {
        "edit_distance": distance,
        "reference_units": reference_length,
        "hypothesis_units": len(hypothesis),
        "error_rate": error_rate,
        "error_percentage": (
            error_rate * 100 if error_rate is not None else None
        ),
    }


def sha256_file(path: Path) -> str:
    """Calculate the SHA-256 hash of an input file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def evaluate(ocr_path: Path, reference_path: Path, output_dir: Path):
    if not ocr_path.is_file():
        raise FileNotFoundError(f"OCR file not found: {ocr_path}")

    if not reference_path.is_file():
        raise FileNotFoundError(
            f"Reference file not found: {reference_path}"
        )

    ocr_raw = read_text(ocr_path)
    reference_raw = read_text(reference_path)

    ocr_normalized = normalize_text(ocr_raw)
    reference_normalized = normalize_text(reference_raw)

    if not reference_normalized:
        raise ValueError("Reference transcription is empty.")

    # Unicode code-point sequences
    cer = calculate_metric(
        list(reference_normalized),
        list(ocr_normalized),
    )

    # Whitespace-separated word sequences
    wer = calculate_metric(
        reference_normalized.split(),
        ocr_normalized.split(),
    )

    # Unicode extended grapheme-cluster sequences
    ger = calculate_metric(
        regex.findall(r"\X", reference_normalized),
        regex.findall(r"\X", ocr_normalized),
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    # Save derived normalized files separately.
    (output_dir / "reference_normalized.txt").write_text(
        reference_normalized,
        encoding="utf-8",
    )

    (output_dir / "ocr_normalized.txt").write_text(
        ocr_normalized,
        encoding="utf-8",
    )

    results = {
        "experiment_id": "19704",
        "normalization": {
            "unicode": "NFC",
            "whitespace": "Collapsed to single spaces",
            "punctuation": "Preserved",
            "spelling": "Preserved",
        },
        "input_files": {
            "ocr_file": str(ocr_path),
            "reference_file": str(reference_path),
            "ocr_sha256": sha256_file(ocr_path),
            "reference_sha256": sha256_file(reference_path),
        },
        "metrics": {
            "CER": cer,
            "WER": wer,
            "GER": ger,
        },
    }

    result_path = output_dir / "evaluation_summary.json"

    result_path.write_text(
        json.dumps(results, ensure_ascii=False, indent=4),
        encoding="utf-8",
    )

    print("\nOCR evaluation completed.")
    print("=" * 45)

    for metric_name, metric_result in results["metrics"].items():
        rate = metric_result["error_rate"]
        percentage = (
            f"{metric_result['error_percentage']:.2f}%"
            if rate is not None
            else "Undefined"
        )

        print(f"{metric_name}:")
        print(f"  Edit distance: {metric_result['edit_distance']}")
        print(f"  Reference units: {metric_result['reference_units']}")
        print(f"  Hypothesis units: {metric_result['hypothesis_units']}")
        print(f"  Error rate: {percentage}")

    print("=" * 45)
    print(f"Results saved to: {result_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate Bengali OCR using CER, WER and GER."
    )

    parser.add_argument(
        "--ocr",
        type=Path,
        default=Path("results/ocr_pilot/19704_raw.txt"),
    )

    parser.add_argument(
        "--reference",
        type=Path,
        default=Path("data/ground_truth/19704_reference.txt"),
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results/ocr_pilot/evaluation_19704"),
    )

    args = parser.parse_args()

    evaluate(
        args.ocr,
        args.reference,
        args.output,
    )


if __name__ == "__main__":
    main()