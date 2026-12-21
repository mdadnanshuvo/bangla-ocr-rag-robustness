
import json
import math
from pathlib import Path
from collections import Counter
from PIL import Image
import warnings
import csv

JSON_FILE = Path(
    r"D:\RAG Research\archive\badlad-train-coco.json"
)

IMAGE_DIR = Path(
    r"D:\RAG Research\archive\badlad_train\badlad_train"
)

OUTPUT = Path(r"D:\RAG Research\audit_reports")
OUTPUT.mkdir(parents=True, exist_ok=True)

with open(JSON_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

images = data["images"]
annotations = data["annotations"]
categories = {c["id"]: c["name"] for c in data["categories"]}

image_map = {img["id"]: img for img in images}

issues = []
annotation_counts = Counter()
zero_annotation_images = set(image_map)

print("Starting geometric annotation validation...\n")

# Validate annotations
for ann in annotations:
    image = image_map.get(ann["image_id"])

    if image is None:
        issues.append(("unknown_image", ann["id"]))
        continue

    zero_annotation_images.discard(ann["image_id"])

    width = image["width"]
    height = image["height"]

    category = categories.get(ann["category_id"], "Unknown")
    annotation_counts[category] += 1

    x, y, w, h = ann["bbox"]

    if not all(math.isfinite(v) for v in [x, y, w, h]):
        issues.append(("non_finite_bbox", ann["id"]))

    elif w <= 0 or h <= 0:
        issues.append(("invalid_bbox_size", ann["id"]))

    elif x < -1 or y < -1 or x + w > width + 1 or y + h > height + 1:
        issues.append(("bbox_out_of_bounds", ann["id"]))

    # Validate polygon coordinates
    segmentation = ann.get("segmentation", [])

    if not isinstance(segmentation, list) or not segmentation:
        issues.append(("missing_segmentation", ann["id"]))
        continue

    for polygon in segmentation:
        if not isinstance(polygon, list) or len(polygon) < 6 or len(polygon) % 2:
            issues.append(("invalid_polygon", ann["id"]))
            continue

        coordinates = polygon

        if not all(math.isfinite(v) for v in coordinates):
            issues.append(("non_finite_polygon", ann["id"]))

# Validate image metadata against actual files
dimension_mismatches = []
unreadable_images = []

for item in images:
    path = IMAGE_DIR / item["file_name"]

    try:
        with warnings.catch_warnings():
            warnings.simplefilter(
                "ignore", Image.DecompressionBombWarning
            )

            with Image.open(path) as img:
                if img.size != (item["width"], item["height"]):
                    dimension_mismatches.append(item["file_name"])

    except Exception as e:
        unreadable_images.append((item["file_name"], str(e)))

print("ANNOTATION COUNTS")
for name, count in annotation_counts.items():
    print(f"{name}: {count}")

print("\nVALIDATION RESULTS")
print("Total annotations:", len(annotations))
print("Annotation issues:", len(issues))
print("Images without annotations:", len(zero_annotation_images))
print("Image dimension mismatches:", len(dimension_mismatches))
print("Unreadable images:", len(unreadable_images))

print("\nISSUE TYPES")
issue_counts = Counter(issue[0] for issue in issues)

for issue, count in issue_counts.items():
    print(issue, count)

print("\nANNOTATION FIELD NAMES")
print(sorted(annotations[0].keys()))

# Export issues
with open(OUTPUT / "annotation_issues.csv", "w",
          newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["issue_type", "annotation_id"])
    writer.writerows(issues)

print("\nReport saved to:", OUTPUT)
print("Validation completed!")
