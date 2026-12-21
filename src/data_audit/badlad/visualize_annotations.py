
import json
import csv
import random
from pathlib import Path
from collections import defaultdict

from PIL import Image, ImageDraw, ImageFont


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(r"D:\RAG Research\archive\badlad_train")

JSON_PATH = Path(r"D:\RAG Research\archive\badlad-train-coco.json")

IMAGE_DIR = BASE_DIR / "badlad_train"

OUTPUT_DIR = Path(r"D:\RAG Research\audit_reports")

ANNOTATED_DIR = OUTPUT_DIR / "annotated_samples"

RANDOM_SEED = 42
SAMPLE_SIZE = 10

# Maximum preview dimensions.
MAX_PREVIEW_WIDTH = 700
MAX_PREVIEW_HEIGHT = 900

# Contact sheet settings.
THUMBNAIL_WIDTH = 360
THUMBNAIL_HEIGHT = 480

COLS = 2

# Category colours.
COLORS = {
    "paragraph": (255, 0, 0),
    "text_box": (0, 180, 255),
    "image": (0, 200, 80),
    "table": (255, 165, 0),
}

DEFAULT_COLOR = (255, 0, 255)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def normalize_name(name):
    return (
        str(name)
        .strip()
        .lower()
        .replace(" ", "_")
        .replace("-", "_")
    )


def get_color(category_name):
    return COLORS.get(
        normalize_name(category_name),
        DEFAULT_COLOR
    )


def resolve_image_path(file_name):

    path = IMAGE_DIR / file_name

    if path.exists():
        return path

    fallback = IMAGE_DIR / Path(file_name).name

    if fallback.exists():
        return fallback

    return None


def calculate_bbox_overlap(box1, box2):
    """
    COCO bbox format:
    [x, y, width, height]

    Returns:
        IoU
        Intersection / smaller bounding-box area
    """

    x1, y1, w1, h1 = box1
    x2, y2, w2, h2 = box2

    left = max(x1, x2)
    top = max(y1, y2)

    right = min(x1 + w1, x2 + w2)
    bottom = min(y1 + h1, y2 + h2)

    intersection = (
        max(0, right - left)
        * max(0, bottom - top)
    )

    area1 = max(0, w1) * max(0, h1)
    area2 = max(0, w2) * max(0, h2)

    union = area1 + area2 - intersection

    iou = intersection / union if union > 0 else 0

    smaller_area = min(area1, area2)

    containment = (
        intersection / smaller_area
        if smaller_area > 0
        else 0
    )

    return iou, containment


def resize_image(image):

    original_width, original_height = image.size

    scale = min(
        MAX_PREVIEW_WIDTH / original_width,
        MAX_PREVIEW_HEIGHT / original_height,
        1.0
    )

    new_width = max(1, round(original_width * scale))
    new_height = max(1, round(original_height * scale))

    resized = image.resize(
        (new_width, new_height),
        Image.Resampling.LANCZOS
    )

    return resized, scale


def draw_annotation(image, annotation, category_name, scale):

    color = get_color(category_name)

    draw = ImageDraw.Draw(image, "RGBA")

    segmentation = annotation.get("segmentation", [])

    # --------------------------------------------------------
    # Draw COCO segmentation polygons.
    # --------------------------------------------------------

    if isinstance(segmentation, list):

        for polygon in segmentation:

            if not isinstance(polygon, list):
                continue

            if len(polygon) < 6 or len(polygon) % 2 != 0:
                continue

            points = []

            for i in range(0, len(polygon), 2):

                x = polygon[i] * scale
                y = polygon[i + 1] * scale

                points.append((x, y))

            if len(points) >= 3:

                draw.polygon(
                    points,
                    fill=(*color, 35),
                    outline=(*color, 255),
                    width=2
                )

    # --------------------------------------------------------
    # Draw bounding boxes.
    # --------------------------------------------------------

    bbox = annotation.get("bbox")

    if bbox and len(bbox) == 4:

        x, y, w, h = bbox

        x1 = x * scale
        y1 = y * scale

        x2 = (x + w) * scale
        y2 = (y + h) * scale

        draw.rectangle(
            [x1, y1, x2, y2],
            outline=(*color, 255),
            width=2
        )

        draw.text(
            (x1 + 3, max(0, y1 - 15)),
            category_name,
            fill=(*color, 255),
            stroke_width=1,
            stroke_fill=(0, 0, 0, 255)
        )

    return image


# ============================================================
# LOAD DATASET
# ============================================================

print("Loading COCO annotations...")

with open(JSON_PATH, "r", encoding="utf-8") as f:
    coco = json.load(f)

images = coco["images"]
annotations = coco["annotations"]
categories = coco["categories"]

category_map = {
    category["id"]: category["name"]
    for category in categories
}

annotations_by_image = defaultdict(list)

for annotation in annotations:
    annotations_by_image[annotation["image_id"]].append(annotation)

print(f"Images: {len(images)}")
print(f"Annotations: {len(annotations)}")
print(f"Categories: {category_map}")


# ============================================================
# RANDOM SAMPLING
# ============================================================

random.seed(RANDOM_SEED)

valid_candidates = [
    image for image in images
    if annotations_by_image[image["id"]]
    and resolve_image_path(image["file_name"]) is not None
]

if len(valid_candidates) < SAMPLE_SIZE:
    raise ValueError(
        f"Only {len(valid_candidates)} valid images found."
    )

selected_images = random.sample(
    valid_candidates,
    SAMPLE_SIZE
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
ANNOTATED_DIR.mkdir(parents=True, exist_ok=True)

print(f"\nSelected {SAMPLE_SIZE} images using seed {RANDOM_SEED}")


# ============================================================
# VISUALIZATION AND OVERLAP ANALYSIS
# ============================================================

annotated_images = []
manifest_rows = []
overlap_rows = []

for index, image_info in enumerate(selected_images, start=1):

    image_id = image_info["id"]
    file_name = image_info["file_name"]

    image_path = resolve_image_path(file_name)

    print(
        f"\n[{index}/{SAMPLE_SIZE}] "
        f"Processing image {image_id}..."
    )

    # Load one image at a time.
    with Image.open(image_path) as source:

        original = source.convert("RGB")

    original_width, original_height = original.size

    # Resize before drawing annotations.
    preview, scale = resize_image(original)

    # Release original image memory.
    original.close()

    image_annotations = annotations_by_image[image_id]

    category_counts = defaultdict(int)

    # Draw all annotations.
    for annotation in image_annotations:

        category_id = annotation["category_id"]

        category_name = category_map.get(
            category_id,
            f"unknown_{category_id}"
        )

        category_counts[category_name] += 1

        preview = draw_annotation(
            preview,
            annotation,
            category_name,
            scale
        )

    output_name = (
        f"sample_{index:02d}_image_{image_id}.png"
    )

    annotated_path = ANNOTATED_DIR / output_name

    preview.save(annotated_path)

    # Keep only the resized preview for contact sheet creation.
    annotated_images.append(
        (image_id, preview.copy())
    )

    manifest_rows.append({
        "sample_number": index,
        "image_id": image_id,
        "file_name": file_name,
        "original_width": original_width,
        "original_height": original_height,
        "preview_width": preview.width,
        "preview_height": preview.height,
        "scale_factor": round(scale, 8),
        "total_annotations": len(image_annotations),
        "category_counts": str(dict(category_counts)),
        "annotated_file": str(annotated_path),
    })

    # --------------------------------------------------------
    # Paragraph vs text_box bbox overlap analysis.
    # --------------------------------------------------------

    paragraphs = [
        a for a in image_annotations
        if normalize_name(
            category_map.get(a["category_id"], "")
        ) == "paragraph"
    ]

    text_boxes = [
        a for a in image_annotations
        if normalize_name(
            category_map.get(a["category_id"], "")
        ) == "text_box"
    ]

    for paragraph in paragraphs:

        for text_box in text_boxes:

            iou, containment = calculate_bbox_overlap(
                paragraph["bbox"],
                text_box["bbox"]
            )

            if containment > 0:

                overlap_rows.append({
                    "image_id": image_id,
                    "paragraph_annotation_id": paragraph["id"],
                    "text_box_annotation_id": text_box["id"],
                    "bbox_iou": round(iou, 6),
                    "intersection_over_smaller_area": round(
                        containment, 6
                    ),
                })

    print(
        f"Annotations: {len(image_annotations)} | "
        f"Preview: {preview.width}x{preview.height} | "
        f"Overlaps: {len(overlap_rows)} cumulative"
    )

    preview.close()


# ============================================================
# CREATE CONTACT SHEET
# ============================================================

ROWS = (SAMPLE_SIZE + COLS - 1) // COLS

CELL_WIDTH = THUMBNAIL_WIDTH + 20
CELL_HEIGHT = THUMBNAIL_HEIGHT + 55

sheet = Image.new(
    "RGB",
    (COLS * CELL_WIDTH, ROWS * CELL_HEIGHT),
    "white"
)

draw = ImageDraw.Draw(sheet)

font = ImageFont.load_default()

for i, (image_id, annotated) in enumerate(annotated_images):

    thumbnail = annotated.copy()

    thumbnail.thumbnail(
        (THUMBNAIL_WIDTH, THUMBNAIL_HEIGHT),
        Image.Resampling.LANCZOS
    )

    col = i % COLS
    row = i // COLS

    x = col * CELL_WIDTH + 10
    y = row * CELL_HEIGHT + 35

    draw.text(
        (x, row * CELL_HEIGHT + 10),
        f"Sample {i + 1} | Image ID: {image_id}",
        fill="black",
        font=font
    )

    sheet.paste(thumbnail, (x, y))

    thumbnail.close()
    annotated.close()


contact_sheet_path = (
    OUTPUT_DIR / "badlad_annotation_contact_sheet.png"
)

sheet.save(contact_sheet_path)

sheet.close()


# ============================================================
# SAVE AUDIT REPORTS
# ============================================================

manifest_path = OUTPUT_DIR / "sample_manifest.csv"

with open(
    manifest_path,
    "w",
    newline="",
    encoding="utf-8-sig"
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=manifest_rows[0].keys()
    )

    writer.writeheader()
    writer.writerows(manifest_rows)


overlap_path = (
    OUTPUT_DIR / "paragraph_textbox_overlap.csv"
)

with open(
    overlap_path,
    "w",
    newline="",
    encoding="utf-8-sig"
) as f:

    fieldnames = [
        "image_id",
        "paragraph_annotation_id",
        "text_box_annotation_id",
        "bbox_iou",
        "intersection_over_smaller_area",
    ]

    writer = csv.DictWriter(
        f,
        fieldnames=fieldnames
    )

    writer.writeheader()
    writer.writerows(overlap_rows)


# ============================================================
# FINAL SUMMARY
# ============================================================

print("\n" + "=" * 55)
print("VISUAL ANNOTATION AUDIT COMPLETED")
print("=" * 55)

print(f"Random seed: {RANDOM_SEED}")
print(f"Images selected: {len(selected_images)}")
print(f"Overlap pairs found: {len(overlap_rows)}")

print("\nGenerated files:")
print(f"Contact sheet: {contact_sheet_path}")
print(f"Sample manifest: {manifest_path}")
print(f"Overlap report: {overlap_path}")
print(f"Individual previews: {ANNOTATED_DIR}")

print("\nOriginal dataset files were not modified.")
