import json
import csv
from pathlib import Path
from collections import Counter, defaultdict

metadata_path = Path("data/metadata/badlad-train-coco.json")
output_dir = Path("results/corpus_preparation")
output_dir.mkdir(parents=True, exist_ok=True)

with metadata_path.open(encoding="utf-8") as f:
    data = json.load(f)

categories = {
    item["id"]: item["name"]
    for item in data["categories"]
}

image_annotations = defaultdict(Counter)

for ann in data["annotations"]:
    image_annotations[ann["image_id"]][
        categories[ann["category_id"]]
    ] += 1

rows = []

for image in data["images"]:
    image_id = image["id"]
    counts = image_annotations[image_id]

    paragraphs = counts["paragraph"]
    text_boxes = counts["text_box"]

    if paragraphs == 0:
        continue

    rows.append({
        "image_id": image_id,
        "file_name": image["file_name"],
        "width": image["width"],
        "height": image["height"],
        "paragraphs": paragraphs,
        "text_boxes": text_boxes,
        "images": counts["image"],
        "tables": counts["table"],
        "has_both": paragraphs > 0 and text_boxes > 0,
        "total_annotations": sum(counts.values()),
    })

rows.sort(
    key=lambda x: (
        not x["has_both"],
        x["width"] * x["height"],
        -x["paragraphs"]
    )
)

output_path = output_dir / "document_candidates.csv"

with output_path.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print("TOTAL CANDIDATE PAGES:", len(rows))
print(
    "Pages with paragraph and text_box:",
    sum(r["has_both"] for r in rows)
)
print("Saved:", output_path)

print("\nFIRST 30 CANDIDATES")

for row in rows[:30]:
    print(
        f'ID={row["image_id"]} | '
        f'{row["width"]}x{row["height"]} | '
        f'paragraphs={row["paragraphs"]} | '
        f'text_boxes={row["text_boxes"]} | '
        f'file={row["file_name"]}'
    )
