
from pathlib import Path
from PIL import Image, ImageDraw

PROJECT_DIR = Path(__file__).resolve().parent
IMAGE_PATH = (
    PROJECT_DIR
    / "badlad_train"
    / "555171d8-c674-45f4-84f0-7dfcf74e5f56.png"
)

OUTPUT_DIR = Path(r"D:\RAG Research\audit_reports")
OUTPUT_PATH = OUTPUT_DIR / "image_9012_ambiguous_crop.png"

image = Image.open(IMAGE_PATH).convert("RGB")

# Region surrounding annotations 263713, 263714 and 263718
crop = image.crop((320, 830, 620, 965))

draw = ImageDraw.Draw(crop)

# Text-box polygon 263718, translated into crop coordinates
polygon = [
    (498.249 - 320, 897.593 - 830),
    (595.249 - 320, 894.093 - 830),
    (595.249 - 320, 915.593 - 830),
    (496.749 - 320, 918.093 - 830),
]

draw.line(polygon + [polygon[0]], fill="red", width=3)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
crop.resize((900, 405)).save(OUTPUT_PATH)

print("Original image size:", image.size)
print("Crop saved to:", OUTPUT_PATH)
