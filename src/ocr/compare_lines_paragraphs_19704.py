import csv
import json
from collections import defaultdict
from pathlib import Path

IMAGE_ID = 19704

metadata_path = Path("data/metadata/badlad-train-coco.json")
tsv_path = Path("results/ocr_pilot/19704_words.tsv")
output_path = Path("results/ocr_pilot/line_paragraph_comparison_19704.json")

with metadata_path.open("r", encoding="utf-8") as f:
    coco = json.load(f)

annotations = [
    ann for ann in coco["annotations"]
    if ann["image_id"] == IMAGE_ID
]

# Group OCR words into individual lines.
lines = defaultdict(list)

with tsv_path.open("r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(
        f, delimiter="\t", quoting=csv.QUOTE_NONE
    )

    for row in reader:
        if row["level"] != "5" or not row["text"].strip():
            continue

        key = (
            int(row["block_num"]),
            int(row["par_num"]),
            int(row["line_num"])
        )

        lines[key].append(row)


def intersection_area(a, b):
    x1 = max(a[0], b[0])
    y1 = max(a[1], b[1])
    x2 = min(a[0] + a[2], b[0] + b[2])
    y2 = min(a[1] + a[3], b[1] + b[3])

    return max(0, x2 - x1) * max(0, y2 - y1)


results = []

for key in sorted(lines):
    words = lines[key]

    x1 = min(int(w["left"]) for w in words)
    y1 = min(int(w["top"]) for w in words)
    x2 = max(int(w["left"]) + int(w["width"]) for w in words)
    y2 = max(int(w["top"]) + int(w["height"]) for w in words)

    line_box = [x1, y1, x2 - x1, y2 - y1]
    line_area = line_box[2] * line_box[3]

    text = " ".join(w["text"] for w in sorted(
        words, key=lambda w: int(w["word_num"])
    ))

    matches = []

    for ann in annotations:
        ann_box = ann["bbox"]
        overlap = intersection_area(line_box, ann_box)

        coverage = overlap / line_area if line_area else 0

        if overlap > 0:
            matches.append({
                "annotation_id": ann["id"],
                "line_coverage": round(coverage, 4)
            })

    matches.sort(
        key=lambda x: x["line_coverage"],
        reverse=True
    )

    results.append({
        "block": key[0],
        "paragraph": key[1],
        "line": key[2],
        "bbox": line_box,
        "text": text,
        "matches": matches
    })


output_path.parent.mkdir(parents=True, exist_ok=True)

with output_path.open("w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print("=" * 85)
print("OCR LINE TO BADLAD PARAGRAPH COMPARISON")
print("=" * 85)

for item in results:
    if item["matches"]:
        best = item["matches"][0]
        assignment = (
            f"Annotation {best['annotation_id']} "
            f"({best['line_coverage']:.1%} line coverage)"
        )
    else:
        assignment = "NO OVERLAP"

    print(
        f"Block {item['block']} | "
        f"y={item['bbox'][1]:4} | "
        f"{assignment}"
    )
    print("  " + item["text"])

print("\nTotal OCR lines:", len(results))
print("Saved:", output_path)
