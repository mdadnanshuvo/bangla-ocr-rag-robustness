
import json
import csv
import random
from pathlib import Path
from collections import defaultdict
from PIL import Image, ImageDraw

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent

JSON_PATH = PROJECT_DIR.parent / "badlad-train-coco.json"
IMAGE_DIR = PROJECT_DIR / "badlad_train"

OUTPUT_DIR = Path(
    r"D:\RAG Research\audit_reports\sample_audit_30"
)

ANNOTATED_DIR = OUTPUT_DIR / "annotated_images"

RANDOM_SEED = 20261218
SAMPLE_SIZE = 30

# Paragraph and text_box are our primary categories.
COLORS = {
    0: "red",       # paragraph
    1: "blue",      # text_box
    2: "green",     # image
    3: "orange",    # table
}

CATEGORY_NAMES = {
    0: "paragraph",
    1: "text_box",
    2: "image",
    3: "table",
}

# --------------------------------------------------
# LOAD ORIGINAL COCO DATA
# --------------------------------------------------

print("Loading original COCO annotations...")

with JSON_PATH.open("r", encoding="utf-8") as f:
    coco = json.load(f)

images = coco["images"]
annotations = coco["annotations"]

print("Images:", len(images))
print("Annotations:", len(annotations))

# --------------------------------------------------
# GROUP ANNOTATIONS BY IMAGE
# --------------------------------------------------

annotations_by_image = defaultdict(list)

for ann in annotations:
    annotations_by_image[ann["image_id"]].append(ann)

eligible_images = [
    image for image in images
    if image["id"] in annotations_by_image
]

print("Images with annotations:", len(eligible_images))

# --------------------------------------------------
# STRATIFIED RANDOM SAMPLING
# --------------------------------------------------

# Sort images by annotation count.
eligible_images.sort(
    key=lambda img: len(annotations_by_image[img["id"]])
)

# Divide into four approximately equal annotation-density groups.
strata = [[], [], [], []]

total = len(eligible_images)

for index, image in enumerate(eligible_images):
    stratum_index = min(3, index * 4 // total)
    strata[stratum_index].append(image)

# Allocate 30 images across four groups.
quotas = [8, 8, 7, 7]

rng = random.Random(RANDOM_SEED)
selected_images = []

for stratum_index, quota in enumerate(quotas):
    group = strata[stratum_index]

    if len(group) < quota:
        raise ValueError(
            f"Not enough images in stratum {stratum_index}"
        )

    selected_images.extend(
        rng.sample(group, quota)
    )

# Shuffle final sample for convenience.
rng.shuffle(selected_images)

print("\nSampling summary:")

for i, quota in enumerate(quotas):
    print(
        f"Stratum {i + 1}: "
        f"{quota} images selected from {len(strata[i])}"
    )
stratum_lookup = {
    image["id"]: index + 1
    for index, group in enumerate(strata)
    for image in group
}
# --------------------------------------------------
# CREATE OUTPUT DIRECTORIES
# --------------------------------------------------

ANNOTATED_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# GENERATE ANNOTATED VISUAL COPIES
# --------------------------------------------------

manifest_rows = []

for position, image_info in enumerate(selected_images, start=1):

    image_id = image_info["id"]
    filename = image_info["file_name"]

    image_path = IMAGE_DIR / filename

    if not image_path.exists():
        print("WARNING: Missing image:", image_path)
        continue

    image = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(image)

    image_annotations = annotations_by_image[image_id]

    for ann in image_annotations:

        category_id = ann["category_id"]
        color = COLORS.get(category_id, "white")

        segmentation = ann.get("segmentation", [])

        if isinstance(segmentation, list):

            for polygon in segmentation:

                if not isinstance(polygon, list):
                    continue

                if len(polygon) < 6 or len(polygon) % 2 != 0:
                    continue

                points = [
                    (polygon[i], polygon[i + 1])
                    for i in range(0, len(polygon), 2)
                ]

                draw.line(
                    points + [points[0]],
                    fill=color,
                    width=2
                )

                x, y = points[0]

                label = (
                    f"{CATEGORY_NAMES.get(category_id, 'unknown')}"
                    f" | ID {ann['id']}"
                )

                draw.text(
                    (x, max(0, y - 12)),
                    label,
                    fill=color
                )

    output_filename = (
        f"sample_{position:02d}_image_{image_id}.png"
    )

    output_path = ANNOTATED_DIR / output_filename

    image.save(output_path)

    category_counts = defaultdict(int)

    for ann in image_annotations:
        category_counts[ann["category_id"]] += 1

    manifest_rows.append({
        "sample_number": position,
        "image_id": image_id,
        "original_filename": filename,
        "annotated_filename": output_filename,
        "annotation_count": len(image_annotations),
        "paragraph_count": category_counts[0],
        "text_box_count": category_counts[1],
        "image_count": category_counts[2],
        "table_count": category_counts[3],
        "review_status": "Not reviewed",
        "confirmed_errors": "",
        "ambiguous_cases": "",
        "review_notes": "",
        "stratum": stratum_lookup[image_id],
"stratum_population": len(
    strata[stratum_lookup[image_id] - 1]
),
"stratum_sample_size": quotas[
    stratum_lookup[image_id] - 1
],
    })

    print(
        f"Generated {position}/30: "
        f"Image {image_id}"
    )

# --------------------------------------------------
# SAVE MANIFEST AND REVIEW LOG
# --------------------------------------------------

csv_path = OUTPUT_DIR / "audit_review_log.csv"

fieldnames = list(manifest_rows[0].keys()) if manifest_rows else []

with csv_path.open(
    "w",
    newline="",
    encoding="utf-8-sig"
) as f:

    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(manifest_rows)

print("\n===================================")
print("30-IMAGE AUDIT SAMPLING COMPLETED")
print("===================================")
print("Seed:", RANDOM_SEED)
print("Images generated:", len(manifest_rows))
print("Annotated images:", ANNOTATED_DIR)
print("Review CSV:", csv_path)

if len(manifest_rows) != SAMPLE_SIZE:
    print(
        "WARNING: Expected 30 images but generated",
        len(manifest_rows)
    )
