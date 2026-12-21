
from pathlib import Path
from PIL import Image
from collections import Counter
import warnings
import csv

ROOT = Path(
    r"D:\RAG Research\archive\badlad_train\badlad_train"
)

OUTPUT = Path(r"D:\RAG Research\audit_reports")
OUTPUT.mkdir(parents=True, exist_ok=True)

THRESHOLD = 89_478_485

large_images = []
small_images = []
failed_images = []

print("Investigating image dimensions...\n")

for file in ROOT.glob("*.png"):
    try:
        # Suppress repeated warnings only for reporting.
        # Pillow's decompression protection remains enabled.
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", Image.DecompressionBombWarning)

            with Image.open(file) as img:
                width, height = img.size
                mode = img.mode

        pixels = width * height
        size_mb = file.stat().st_size / (1024 * 1024)

        record = {
            "filename": file.name,
            "width": width,
            "height": height,
            "pixels": pixels,
            "size_mb": round(size_mb, 3),
            "mode": mode
        }

        if pixels > THRESHOLD:
            large_images.append(record)

        if width < 300 or height < 300:
            small_images.append(record)

    except Exception as e:
        failed_images.append({
            "filename": file.name,
            "error": str(e)
        })

print("Images exceeding threshold:", len(large_images))
print("Very small images:", len(small_images))
print("Failed images:", len(failed_images))

print("\nLARGEST IMAGES:")

large_images.sort(
    key=lambda x: x["pixels"],
    reverse=True
)

for item in large_images[:20]:
    print(item)

# Save reports separately from original dataset.
report = OUTPUT / "large_images.csv"

if large_images:
    with open(report, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=large_images[0].keys()
        )
        writer.writeheader()
        writer.writerows(large_images)

print("\nReport saved:", report)
print("Audit completed.")
