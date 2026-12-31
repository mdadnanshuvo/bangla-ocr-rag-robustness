import csv
from pathlib import Path

source = Path("results/corpus_preparation/document_candidates.csv")
output = Path("results/corpus_preparation/filtered_candidates.csv")

with source.open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

candidates = []

for row in rows:
    width = int(row["width"])
    height = int(row["height"])
    paragraphs = int(row["paragraphs"])
    text_boxes = int(row["text_boxes"])
    image_id = int(row["image_id"])

    if image_id == 19704:
        continue

    if not (1500 <= width <= 4000):
        continue

    if not (2000 <= height <= 5000):
        continue

    if not (3 <= paragraphs <= 20):
        continue

    candidates.append(row)

# Prefer pages with both annotation types.
candidates.sort(
    key=lambda r: (
        int(r["text_boxes"]) == 0,
        abs(int(r["width"]) - 2048)
        + abs(int(r["height"]) - 3072)
    )
)

with output.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=candidates[0].keys()
    )
    writer.writeheader()
    writer.writerows(candidates)

print("FILTERED CANDIDATES:", len(candidates))
print("\nTOP 30 CANDIDATES")

for row in candidates[:30]:
    print(
        f'ID={row["image_id"]} | '
        f'{row["width"]}x{row["height"]} | '
        f'paragraphs={row["paragraphs"]} | '
        f'text_boxes={row["text_boxes"]} | '
        f'{row["file_name"]}'
    )

print("\nSaved:", output)
