
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------
BASE = Path(r"D:\RAG Research\archive\badlad_train\badlad_train")

JSON_PATH = Path(
    r"D:\RAG Research\archive\badlad-train-coco.json"
)

OUTPUT = Path(
    r"D:\RAG Research\audit_reports\priority_review_8024_9012"
)

OUTPUT.mkdir(parents=True, exist_ok=True)

TARGETS = {
    8024: "8a17faac-a7f6-4758-8fb9-aa25b27f9d94.png",
    9012: "555171d8-c674-45f4-84f0-7dfcf74e5f56.png",
}

COLORS = {
    "paragraph": (30, 140, 255),
    "text_box": (255, 65, 65),
    "image": (30, 190, 100),
    "table": (210, 130, 20),
}

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

with open(JSON_PATH, "r", encoding="utf-8") as f:
    coco = json.load(f)

images = {x["id"]: x for x in coco["images"]}

categories = {
    x["id"]: x["name"] for x in coco["categories"]
}

annotations = coco["annotations"]

try:
    font = ImageFont.truetype("arial.ttf", 18)
except OSError:
    font = ImageFont.load_default()

# --------------------------------------------------
# DRAW ANNOTATIONS
# --------------------------------------------------

for image_id, filename in TARGETS.items():

    image_path = BASE / filename

    if not image_path.exists():
        raise FileNotFoundError(image_path)

    image = Image.open(image_path).convert("RGBA")

    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    matching = [
        a for a in annotations
        if a["image_id"] == image_id
    ]

    print(f"\nImage {image_id}: {len(matching)} annotations")

    for ann in matching:

        ann_id = ann["id"]
        category = categories[ann["category_id"]]

        color = COLORS.get(category, (255, 255, 0))

        segmentation = ann.get("segmentation", [])

        if isinstance(segmentation, dict):
            continue

        polygons = []

        for segment in segmentation:

            if len(segment) < 6:
                continue

            points = [
                (segment[i], segment[i + 1])
                for i in range(0, len(segment), 2)
            ]

            polygons.append(points)

        if not polygons:
            print("No polygon:", ann_id)
            continue

        for points in polygons:

            draw.polygon(
                points,
                fill=(*color, 35),
                outline=(*color, 255),
                width=3
            )

        # Annotation label position
        points = polygons[0]

        cx = sum(x for x, y in points) / len(points)
        cy = sum(y for x, y in points) / len(points)

        label = f"{ann_id} | {category}"

        bbox = draw.textbbox((0, 0), label, font=font)

        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]

        x = max(0, min(cx, image.width - tw - 8))
        y = max(0, min(cy, image.height - th - 8))

        draw.rectangle(
            (x, y, x + tw + 8, y + th + 8),
            fill=(*color, 235)
        )

        draw.text(
            (x + 4, y + 4),
            label,
            fill=(255, 255, 255, 255),
            font=font
        )

    result = Image.alpha_composite(image, overlay)

    output_path = OUTPUT / f"badlad_{image_id}_overlay.png"

    result.convert("RGB").save(output_path)

    print("Saved:", output_path)

print("\nBoth priority images exported successfully.")
