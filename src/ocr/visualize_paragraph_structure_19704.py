import csv
import json
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

IMAGE_ID = 19704

IMAGE_PATH = Path(
    r"archive\badlad_train\badlad_train"
    r"\f14c10ee-ca4d-45da-9e39-8805bf4c0165.png"
)

COCO_PATH = Path("data/metadata/badlad-train-coco.json")
TSV_PATH = Path("results/ocr_pilot/19704_words.tsv")

OUTPUT_PATH = Path(
    "results/ocr_pilot/polygon_structural_19704/"
    "paragraph_structure_overlay_19704.jpg"
)

# --------------------------------------------------
# Load original image
# --------------------------------------------------

image = Image.open(IMAGE_PATH).convert("RGB")
draw = ImageDraw.Draw(image)
font = ImageFont.load_default()

# --------------------------------------------------
# Load BaDLAD reference paragraph polygons
# --------------------------------------------------

with COCO_PATH.open("r", encoding="utf-8") as f:
    coco = json.load(f)

reference_annotations = [
    ann for ann in coco["annotations"]
    if ann["image_id"] == IMAGE_ID
    and ann["category_id"] == 0
]

for ann in reference_annotations:

    for coordinates in ann.get("segmentation", []):

        if len(coordinates) < 6:
            continue

        points = [
            (int(round(coordinates[i])),
             int(round(coordinates[i + 1])))
            for i in range(0, len(coordinates), 2)
        ]

        draw.polygon(
            points,
            outline="red",
            width=4
        )

        min_x = min(x for x, y in points)
        min_y = min(y for x, y in points)

        label = f"GT-{ann['id']}"

        draw.text(
            (min_x, max(0, min_y - 15)),
            label,
            fill="red",
            font=font,
            stroke_width=2,
            stroke_fill="white"
        )

# --------------------------------------------------
# Group OCR words into Tesseract paragraphs
# --------------------------------------------------

paragraphs = defaultdict(list)

with TSV_PATH.open(
    "r",
    encoding="utf-8-sig",
    newline=""
) as f:

    reader = csv.DictReader(
        f,
        delimiter="\t",
        quoting=csv.QUOTE_NONE
    )

    for row in reader:

        if row["level"] != "5" or not row["text"].strip():
            continue

        key = (
            int(row["block_num"]),
            int(row["par_num"])
        )

        paragraphs[key].append(row)

# --------------------------------------------------
# Draw OCR paragraph bounding boxes
# --------------------------------------------------

for key, words in sorted(paragraphs.items()):

    block_id, paragraph_id = key

    left = min(int(w["left"]) for w in words)
    top = min(int(w["top"]) for w in words)

    right = max(
        int(w["left"]) + int(w["width"])
        for w in words
    )

    bottom = max(
        int(w["top"]) + int(w["height"])
        for w in words
    )

    draw.rectangle(
        (left, top, right, bottom),
        outline="blue",
        width=4
    )

    label = f"OCR-B{block_id}-P{paragraph_id}"

    draw.text(
        (left, min(image.height - 15, bottom + 2)),
        label,
        fill="blue",
        font=font,
        stroke_width=2,
        stroke_fill="white"
    )

# --------------------------------------------------
# Add legend
# --------------------------------------------------

legend = [
    ("RED: BaDLAD reference paragraphs", "red"),
    ("BLUE: Tesseract OCR paragraphs", "blue")
]

legend_x = 15
legend_y = 15

for text, color in legend:

    draw.rectangle(
        (legend_x, legend_y, legend_x + 18, legend_y + 12),
        fill=color
    )

    draw.text(
        (legend_x + 25, legend_y - 2),
        text,
        fill="black",
        font=font,
        stroke_width=2,
        stroke_fill="white"
    )

    legend_y += 22

# --------------------------------------------------
# Save
# --------------------------------------------------

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

image.save(
    OUTPUT_PATH,
    quality=95
)

print("Saved:", OUTPUT_PATH)
print("Image dimensions:", image.size)
print("Reference paragraphs:", len(reference_annotations))
print("OCR paragraphs:", len(paragraphs))
