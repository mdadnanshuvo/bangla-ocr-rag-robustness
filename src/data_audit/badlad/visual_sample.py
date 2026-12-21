
from pathlib import Path
from PIL import Image, ImageDraw
import random
import warnings
import math

ROOT = Path(
    r"D:\RAG Research\archive\badlad_train\badlad_train"
)

OUTPUT = Path(r"D:\RAG Research\audit_reports")
OUTPUT.mkdir(parents=True, exist_ok=True)

SAMPLE_SIZE = 20
SEED = 42

files = list(ROOT.glob("*.png"))

# Exclude the exceptionally large image for this
# initial sample to avoid unnecessary memory usage.
normal_files = []

for file in files:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter(
                "ignore", Image.DecompressionBombWarning
            )
            with Image.open(file) as img:
                if img.width * img.height <= 89_478_485:
                    normal_files.append(file)
    except Exception:
        continue

random.seed(SEED)
samples = random.sample(
    normal_files,
    min(SAMPLE_SIZE, len(normal_files))
)

COLS = 4
CELL_W = 320
CELL_H = 380

ROWS = math.ceil(len(samples) / COLS)

sheet = Image.new(
    "RGB",
    (COLS * CELL_W, ROWS * CELL_H),
    "white"
)

draw = ImageDraw.Draw(sheet)

for i, file in enumerate(samples):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter(
                "ignore", Image.DecompressionBombWarning
            )

            with Image.open(file) as img:
                original_size = img.size
                img.thumbnail((290, 320))
                thumbnail = img.convert("RGB")

        col = i % COLS
        row = i // COLS

        x = col * CELL_W
        y = row * CELL_H

        paste_x = x + (CELL_W - thumbnail.width) // 2
        paste_y = y + 10

        sheet.paste(thumbnail, (paste_x, paste_y))

        draw.text(
            (x + 8, y + 335),
            f"Sample {i+1}: {file.name[:20]}",
            fill="black"
        )

        draw.text(
            (x + 8, y + 355),
            f"Original: {original_size}",
            fill="black"
        )

    except Exception as e:
        print("Error:", file.name, e)

output_file = OUTPUT / "badlad_visual_sample.png"

sheet.save(output_file)

print("Samples:", len(samples))
print("Random seed:", SEED)
print("Contact sheet:", output_file)
print("Visual sampling completed!")
