import json
from pathlib import Path
from collections import Counter

metadata_path = Path("data/metadata/badlad-train-coco.json")

with metadata_path.open("r", encoding="utf-8") as f:
    data = json.load(f)

image_id = 19704

categories = {
    category["id"]: category["name"]
    for category in data["categories"]
}

image = next(
    item for item in data["images"]
    if item["id"] == image_id
)

annotations = [
    item for item in data["annotations"]
    if item["image_id"] == image_id
]

print("=" * 65)
print("IMAGE 19704: ANNOTATION INSPECTION")
print("=" * 65)

print(f"Filename: {image['file_name']}")
print(f"Dimensions: {image['width']} x {image['height']}")
print(f"Total annotations: {len(annotations)}")

counts = Counter(
    categories.get(item["category_id"], "unknown")
    for item in annotations
)

print("\nCategory counts:")
for category, count in counts.items():
    print(f"  {category}: {count}")

print("\nFirst 25 annotated regions:")
print("-" * 65)

for item in annotations[:25]:
    x, y, width, height = item["bbox"]

    print(
        f"Annotation {item['id']} | "
        f"{categories.get(item['category_id'], 'unknown')} | "
        f"x={x:.1f}, y={y:.1f}, "
        f"w={width:.1f}, h={height:.1f}"
    )
