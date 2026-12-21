
import json
from pathlib import Path
from PIL import Image, ImageDraw

BASE = Path(r"D:\RAG Research\archive\badlad_train\badlad_train")
IMAGE_PATH = BASE / "555171d8-c674-45f4-84f0-7dfcf74e5f56.png"

COCO_JSON = Path(r"D:\RAG Research\archive\badlad-train-coco.json")

OUTPUT_DIR = Path(
    r"D:\RAG Research\audit_reports\priority_review_8024_9012"
)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TARGET_IDS = {263713, 263714, 263718}

with open(COCO_JSON, "r", encoding="utf-8") as f:
    coco = json.load(f)

image = Image.open(IMAGE_PATH).convert("RGBA")
overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
draw = ImageDraw.Draw(overlay)

colors = {
    "paragraph": (30, 120, 255, 255),
    "text_box": (255, 40, 40, 255),
}

for ann in coco["annotations"]:
    if ann["id"] not in TARGET_IDS:
        continue

    category = next(
        c["name"] for c in coco["categories"]
        if c["id"] == ann["category_id"]
    )

    color = colors.get(category, (255, 165, 0, 255))

    for segmentation in ann.get("segmentation", []):
        if len(segmentation) < 6:
            continue

        points = [
            (segmentation[i], segmentation[i + 1])
            for i in range(0, len(segmentation), 2)
        ]

        # Outline only: no fill and no annotation labels.
        draw.line(points + [points[0]], fill=color, width=3)

result = Image.alpha_composite(image, overlay).convert("RGB")

output = OUTPUT_DIR / "badlad_9012_clean_overlay.png"
result.save(output)

print(f"Saved: {output}")
print("Blue = paragraph | Red = text_box")
