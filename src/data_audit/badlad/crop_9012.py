
import json
from pathlib import Path
from PIL import Image

BASE = Path(
    r"D:\RAG Research\archive\badlad_train\badlad_train"
)

IMAGE_PATH = BASE / (
    "555171d8-c674-45f4-84f0-7dfcf74e5f56.png"
)

COCO_JSON = Path(
    r"D:\RAG Research\archive\badlad-train-coco.json"
)

OUTPUT_DIR = Path(
    r"D:\RAG Research\audit_reports\priority_review_8024_9012"
)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TARGET_IDS = {263713, 263714, 263718}
MARGIN = 150
UPSCALE = 3

with open(COCO_JSON, "r", encoding="utf-8") as f:
    coco = json.load(f)

img = Image.open(IMAGE_PATH).convert("RGB")

annotations = [
    ann for ann in coco["annotations"]
    if ann["id"] in TARGET_IDS
]

if len(annotations) != 3:
    raise ValueError(
        f"Expected 3 annotations, found {len(annotations)}"
    )

all_x = []
all_y = []

for ann in annotations:
    for polygon in ann.get("segmentation", []):
        all_x.extend(polygon[0::2])
        all_y.extend(polygon[1::2])

if not all_x or not all_y:
    raise ValueError("No polygon coordinates found.")

left = max(0, int(min(all_x)) - MARGIN)
top = max(0, int(min(all_y)) - MARGIN)
right = min(img.width, int(max(all_x)) + MARGIN)
bottom = min(img.height, int(max(all_y)) + MARGIN)

crop = img.crop((left, top, right, bottom))

large_crop = crop.resize(
    (crop.width * UPSCALE, crop.height * UPSCALE),
    Image.Resampling.LANCZOS
)

output = OUTPUT_DIR / "badlad_9012_highres_crop.png"
large_crop.save(output)

print("Original image dimensions:", img.size)
print("Crop coordinates:", (left, top, right, bottom))
print("Crop dimensions:", crop.size)
print("Upscaled dimensions:", large_crop.size)
print("Saved:", output)
