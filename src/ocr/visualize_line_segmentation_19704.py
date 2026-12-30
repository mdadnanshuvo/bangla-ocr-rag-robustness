import csv
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

image_path = Path(
    r"archive\badlad_train\badlad_train"
    r"\f14c10ee-ca4d-45da-9e39-8805bf4c0165.png"
)

tsv_path = Path("results/ocr_pilot/19704_words.tsv")

output_path = Path(
    "results/ocr_pilot/error_analysis_19704/"
    "ocr_line_segmentation_overlay_19704.jpg"
)

image = Image.open(image_path).convert("RGB")
draw = ImageDraw.Draw(image)

lines = defaultdict(list)

with tsv_path.open("r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(
        f, delimiter="\t", quoting=csv.QUOTE_NONE
    )

    for row in reader:
        if row["level"] != "5" or not row["text"].strip():
            continue

        key = (
            int(row["block_num"]),
            int(row["par_num"]),
            int(row["line_num"])
        )

        lines[key].append(row)

colors = {
    1: "red",
    2: "blue",
    3: "green",
    4: "magenta"
}

font = ImageFont.load_default()

for key, words in sorted(lines.items()):
    block_id, paragraph_id, line_id = key

    x1 = min(int(w["left"]) for w in words)
    y1 = min(int(w["top"]) for w in words)
    x2 = max(int(w["left"]) + int(w["width"]) for w in words)
    y2 = max(int(w["top"]) + int(w["height"]) for w in words)

    color = colors.get(block_id, "yellow")

    draw.rectangle(
        (x1, y1, x2, y2),
        outline=color,
        width=4
    )

    label = f"B{block_id}-P{paragraph_id}-L{line_id}"

    draw.text(
        (x1, max(0, y1 - 15)),
        label,
        fill=color,
        font=font
    )

output_path.parent.mkdir(parents=True, exist_ok=True)
image.save(output_path, quality=95)

print("Saved:", output_path)
print("OCR lines drawn:", len(lines))
print("Image dimensions:", image.size)
