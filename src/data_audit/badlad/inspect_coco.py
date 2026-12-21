
import json
from pathlib import Path
from collections import Counter

JSON_FILE = Path(
    r"D:\RAG Research\archive\badlad-train-coco.json"
)

IMAGE_DIR = Path(
    r"D:\RAG Research\archive\badlad_train\badlad_train"
)

print("Loading BaDLAD COCO annotations...\n")

with open(JSON_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

# 1. General structure
print("TOP-LEVEL KEYS:")
print(list(data.keys()))

# 2. Dataset information
print("\nDATASET INFORMATION:")
print(json.dumps(data.get("info", {}), indent=2, ensure_ascii=False))

# 3. Counts
images = data.get("images", [])
annotations = data.get("annotations", [])
categories = data.get("categories", [])

print("\nDATASET COUNTS")
print("Images:", len(images))
print("Annotations:", len(annotations))
print("Categories:", len(categories))

# 4. Category information
print("\nCATEGORIES:")
category_names = {}

for category in categories:
    category_names[category["id"]] = category["name"]
    print(category)

# 5. Annotation distribution
distribution = Counter(
    ann["category_id"] for ann in annotations
)

print("\nANNOTATION DISTRIBUTION:")

for category_id, count in distribution.most_common():
    name = category_names.get(category_id, "Unknown")
    print(f"{name}: {count}")

# 6. Annotation structure
print("\nFIRST 3 ANNOTATIONS:")
for ann in annotations[:3]:
    print(json.dumps(ann, ensure_ascii=False)[:1500])

# 7. Image metadata
print("\nFIRST 5 IMAGE RECORDS:")
for img in images[:5]:
    print(img)

# 8. Image-to-annotation matching
image_ids = {img["id"] for img in images}
annotation_image_ids = {
    ann["image_id"] for ann in annotations
}

print("\nIMAGE REFERENCE VALIDATION")
print("Unique annotated image IDs:", len(annotation_image_ids))
print("Annotations referencing unknown images:",
      len(annotation_image_ids - image_ids))

# 9. Check whether actual image files exist
missing = []

for img in images:
    filename = img["file_name"]
    image_path = IMAGE_DIR / filename

    if not image_path.exists():
        missing.append(filename)

print("Missing image files:", len(missing))
print("First missing filenames:", missing[:10])

print("\nCOCO INSPECTION COMPLETED!")
