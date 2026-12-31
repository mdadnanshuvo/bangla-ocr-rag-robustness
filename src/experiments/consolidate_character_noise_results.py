import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

BASE = ROOT / "results/controlled_noise/character_level"
EVALUATION_DIR = BASE / "evaluation"

MANIFEST_PATH = BASE / "character_noise_manifest.json"

manifest = json.loads(
    MANIFEST_PATH.read_text(encoding="utf-8")
)

rows = []
reference_hashes = set()

for condition, noise in manifest["conditions"].items():

    summary_path = (
        EVALUATION_DIR / condition / "evaluation_summary.json"
    )

    if not summary_path.exists():
        raise FileNotFoundError(summary_path)

    summary = json.loads(
        summary_path.read_text(encoding="utf-8")
    )

    metrics = summary["metrics"]
    files = summary["input_files"]

    reference_hashes.add(files["reference_sha256"])

    if files["ocr_sha256"] != noise["output_sha256"]:
        raise ValueError(
            f"OCR hash mismatch in condition {condition}"
        )

    if files["reference_sha256"] != manifest["source_sha256"]:
        raise ValueError(
            f"Reference hash mismatch in condition {condition}"
        )

    row = {
        "condition": condition,
        "target_noise_percentage": noise["target_rate"] * 100,
        "actual_noise_percentage": (
            noise["actual_corruption_rate"] * 100
        ),
        "eligible_graphemes": noise["eligible_graphemes"],
        "corrupted_graphemes": noise["actual_corrupted_graphemes"],
        "CER_edit_distance": metrics["CER"]["edit_distance"],
        "CER_reference_units": metrics["CER"]["reference_units"],
        "CER_percentage": metrics["CER"]["error_percentage"],
        "WER_edit_distance": metrics["WER"]["edit_distance"],
        "WER_reference_units": metrics["WER"]["reference_units"],
        "WER_percentage": metrics["WER"]["error_percentage"],
        "GER_edit_distance": metrics["GER"]["edit_distance"],
        "GER_reference_units": metrics["GER"]["reference_units"],
        "GER_percentage": metrics["GER"]["error_percentage"],
        "operation_counts": noise["operation_counts"],
        "seed": noise["seed"],
        "ocr_sha256": files["ocr_sha256"],
        "reference_sha256": files["reference_sha256"],
    }

    rows.append(row)

if len(reference_hashes) != 1:
    raise ValueError("Different reference files were used!")

rows.sort(key=lambda row: row["target_noise_percentage"])

csv_path = EVALUATION_DIR / "character_noise_comparison.csv"
json_path = EVALUATION_DIR / "character_noise_comparison.json"

csv_columns = [
    key for key in rows[0]
    if key != "operation_counts"
]

with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=csv_columns + ["operation_counts"])
    writer.writeheader()

    for row in rows:
        csv_row = row.copy()
        csv_row["operation_counts"] = json.dumps(
            row["operation_counts"],
            ensure_ascii=False
        )
        writer.writerow(csv_row)

report = {
    "experiment": "Bengali character-level synthetic noise evaluation",
    "experiment_id": "19704",
    "normalization": manifest["normalization"],
    "source_sha256": manifest["source_sha256"],
    "random_seed": manifest["random_seed"],
    "total_graphemes": manifest["total_graphemes"],
    "eligible_graphemes": manifest["eligible_graphemes"],
    "number_of_conditions": len(rows),
    "conditions": rows,
}

json_path.write_text(
    json.dumps(report, ensure_ascii=False, indent=4),
    encoding="utf-8"
)

print("CONSOLIDATION COMPLETED")
print("Conditions:", len(rows))
print("Reference consistency: PASS")
print("OCR hash validation: PASS")
print("\nComparison table:\n")

for row in rows:
    print(
        f'{row["condition"]:>5} | '
        f'Noise: {row["actual_noise_percentage"]:6.2f}% | '
        f'CER: {row["CER_percentage"]:6.2f}% | '
        f'WER: {row["WER_percentage"]:6.2f}% | '
        f'GER: {row["GER_percentage"]:6.2f}%'
    )

print("\nSaved:")
print(csv_path)
print(json_path)
