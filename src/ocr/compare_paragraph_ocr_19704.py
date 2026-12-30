import json
from pathlib import Path

metadata_path = Path("data/metadata/badlad-train-coco.json")
ocr_path = Path("results/ocr_pilot/19704_words.tsv")
output_path = Path("results/ocr_pilot/paragraph_ocr_comparison_19704.json")

image_id = 19704

with metadata_path.open("r", encoding="utf-8") as f:
    coco = json.load(f)

image = next(img for img in coco["images"] if img["id"] == image_id)

annotations = [
    ann for ann in coco["annotations"]
    if ann["image_id"] == image_id
]

# Read OCR word boxes without interpreting quotation marks as CSV syntax.
import csv
from collections import defaultdict

blocks = defaultdict(list)

with ocr_path.open("r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(
        f, delimiter="\t", quoting=csv.QUOTE_NONE
    )

    for row in reader:
        if row["level"] != "5" or not row["text"].strip():
            continue

        blocks[int(row["block_num"])].append({
            "text": row["text"],
            "left": int(row["left"]),
            "top": int(row["top"]),
            "width": int(row["width"]),
            "height": int(row["height"])
        })

def intersection_area(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b

    x_overlap = max(0, min(ax + aw, bx + bw) - max(ax, bx))
    y_overlap = max(0, min(ay + ah, by + bh) - max(ay, by))

    return x_overlap * y_overlap

def area(box):
    return box[2] * box[3]

results = []

for ann in sorted(annotations, key=lambda x: x["id"]):
    paragraph_box = ann["bbox"]

    paragraph_result = {
        "annotation_id": ann["id"],
        "category_id": ann["category_id"],
        "bbox": paragraph_box,
        "overlapping_blocks": []
    }

    for block_id, words in sorted(blocks.items()):
        x1 = min(w["left"] for w in words)
        y1 = min(w["top"] for w in words)
        x2 = max(w["left"] + w["width"] for w in words)
        y2 = max(w["top"] + w["height"] for w in words)

        block_box = [x1, y1, x2 - x1, y2 - y1]

        intersection = intersection_area(paragraph_box, block_box)

        if intersection > 0:
            paragraph_result["overlapping_blocks"].append({
                "block_id": block_id,
                "intersection_area": intersection,
                "paragraph_coverage": round(
                    intersection / area(paragraph_box), 4
                ),
                "block_coverage": round(
                    intersection / area(block_box), 4
                )
            })

    results.append(paragraph_result)

output_path.parent.mkdir(parents=True, exist_ok=True)

with output_path.open("w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print("Image ID:", image_id)
print("BaDLAD paragraph annotations:", len(annotations))
print("Tesseract OCR blocks:", len(blocks))
print("\nPARAGRAPH-TO-BLOCK OVERLAP")

for item in results:
    print(f"\nAnnotation {item['annotation_id']}:")
    if not item["overlapping_blocks"]:
        print("  No OCR block overlap")
    else:
        for match in item["overlapping_blocks"]:
            print(
                f"  Block {match['block_id']} | "
                f"paragraph coverage={match['paragraph_coverage']:.2%} | "
                f"block coverage={match['block_coverage']:.2%}"
            )

print("\nSaved:", output_path)
