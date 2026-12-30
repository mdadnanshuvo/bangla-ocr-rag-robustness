import json
from pathlib import Path
from PIL import Image, ImageDraw

image_path = Path(
    "archive/badlad_train/badlad_train/"
    "f14c10ee-ca4d-45da-9e39-8805bf4c0165.png"
)

metadata_path = Path("data/metadata/badlad-train-coco.json")

with metadata_path.open("r", encoding="utf-8") as f:
    data = json.load(f)

image = Image.open(image_path).convert("RGB")
draw = ImageDraw.Draw(image)

annotations = [
    item for item in data["annotations"]
    if item["image_id"] == 19704
]

for item in annotations:
    x, y, width, height = item["bbox"]

    x2 = x + width
    y2 = y + height

    draw.rectangle(
        (x, y, x2, y2),
        outline="red",
        width=5
    )

    draw.text(
        (x + 5, y + 5),
        str(item["id"]),
        fill="blue",
        stroke_width=2,
        stroke_fill="white"
    )

output_path = Path(
    "results/ocr_pilot/error_analysis_19704/"
    "image_19704_annotated.jpg"
)

image.save(output_path, quality=95)

print("Annotated image saved:", output_path)
print("Total regions drawn:", len(annotations))
