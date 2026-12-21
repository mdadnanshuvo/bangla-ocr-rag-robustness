
import json
from pathlib import Path


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[3]

JSON_PATH = (
    PROJECT_ROOT
    / "data"
    / "metadata"
    / "badlad-train-coco.json"
)


# --------------------------------------------------
# TARGET ANNOTATIONS AND IMAGES
# --------------------------------------------------

TARGET_ANNOTATION_IDS = {
    249010, 249011, 249012, 249013, 249015, 249017,
    263713, 263714, 263718
}

TARGET_IMAGE_IDS = {8024, 9012}


# --------------------------------------------------
# LOAD COCO DATASET
# --------------------------------------------------

print("Loading COCO annotation file...")
print(f"Project root: {PROJECT_ROOT}")
print(f"JSON path: {JSON_PATH}")

if not JSON_PATH.exists():
    raise FileNotFoundError(
        f"COCO annotation file not found: {JSON_PATH}"
    )

with JSON_PATH.open("r", encoding="utf-8") as f:
    coco = json.load(f)


# --------------------------------------------------
# BUILD LOOKUP DICTIONARIES
# --------------------------------------------------

categories = {
    category["id"]: category["name"]
    for category in coco.get("categories", [])
}

images = {
    image["id"]: image
    for image in coco.get("images", [])
}


# --------------------------------------------------
# CATEGORY DEFINITIONS
# --------------------------------------------------

print("\n=== CATEGORY DEFINITIONS ===")

for category in coco.get("categories", []):
    print(category)


# --------------------------------------------------
# TARGET IMAGE RECORDS
# --------------------------------------------------

print("\n=== TARGET IMAGE RECORDS ===")

for image_id in sorted(TARGET_IMAGE_IDS):
    print(
        json.dumps(
            images.get(
                image_id,
                {"error": "Image not found"}
            ),
            ensure_ascii=False,
            indent=2
        )
    )


# --------------------------------------------------
# TARGET ANNOTATION RECORDS
# --------------------------------------------------

print("\n=== TARGET ANNOTATION RECORDS ===")

found = set()

for annotation in coco.get("annotations", []):

    if annotation.get("id") in TARGET_ANNOTATION_IDS:

        found.add(annotation["id"])

        record = dict(annotation)

        record["category_name"] = categories.get(
            annotation.get("category_id"),
            "UNKNOWN"
        )

        print("\n" + "=" * 70)

        print(
            json.dumps(
                record,
                ensure_ascii=False,
                indent=2
            )
        )


# --------------------------------------------------
# SUMMARY
# --------------------------------------------------

missing = TARGET_ANNOTATION_IDS - found

print("\n=== SUMMARY ===")

print("Requested annotation IDs:", len(TARGET_ANNOTATION_IDS))
print("Found annotation IDs:", len(found))
print("Missing annotation IDs:", sorted(missing))

print("\nInspection completed. Original JSON was not modified.")
