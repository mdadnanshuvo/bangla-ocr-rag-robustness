
import json
from pathlib import Path

json_path = Path(
    r"D:\RAG Research\archive\badlad-train-coco.json"
)

target_annotation_ids = {
    416769, 416770, 416771, 416775, 416776,
    186001, 186002,
    *range(191498, 191512),
    *range(345253, 345262),
    *range(363746, 363757),

    # Original investigations
    249010, 249013, 249017, 249011, 249012,
    249015, 263713, 263718, 263714
}

with open(json_path, "r", encoding="utf-8") as f:
    coco = json.load(f)

images = {
    image["id"]: image
    for image in coco["images"]
}

categories = {
    category["id"]: category["name"]
    for category in coco["categories"]
}

annotations_by_id = {
    annotation["id"]: annotation
    for annotation in coco["annotations"]
}

print("\nANNOTATION ID MAPPING\n")

found_images = {}

for annotation_id in sorted(target_annotation_ids):
    annotation = annotations_by_id.get(annotation_id)

    if annotation is None:
        print(f"{annotation_id}: NOT FOUND")
        continue

    image_id = annotation["image_id"]
    image_info = images.get(image_id, {})

    category = categories.get(
        annotation.get("category_id"), "unknown"
    )

    found_images.setdefault(image_id, []).append(
        annotation_id
    )

    print(
        f"Annotation: {annotation_id} | "
        f"Image ID: {image_id} | "
        f"Filename: {image_info.get('file_name')} | "
        f"Category: {category}"
    )

print("\nUNIQUE IMAGE SUMMARY\n")

for image_id, annotation_ids in sorted(found_images.items()):
    image_info = images[image_id]

    print({
        "image_id": image_id,
        "filename": image_info.get("file_name"),
        "width": image_info.get("width"),
        "height": image_info.get("height"),
        "matched_annotations": annotation_ids
    })
