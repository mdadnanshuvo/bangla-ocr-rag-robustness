import csv
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

project = Path.cwd()
image_dir = project / "archive" / "badlad_train" / "badlad_train"
csv_path = project / "results" / "corpus_preparation" / "filtered_candidates.csv"
output_path = project / "results" / "corpus_preparation" / "candidate_contact_sheet.png"

selected_ids = {
    17906, 19327, 18346, 5336, 16798,
    16799, 19714, 11353, 19087, 13104
}

with csv_path.open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

selected = [
    row for row in rows
    if int(row["image_id"]) in selected_ids
]

selected.sort(key=lambda r: selected_ids.__contains__(int(r["image_id"])))

cell_w, cell_h = 320, 490
thumb_w, thumb_h = 300, 420
columns = 5
rows_count = (len(selected) + columns - 1) // columns

sheet = Image.new(
    "RGB",
    (columns * cell_w, rows_count * cell_h),
    "white"
)
draw = ImageDraw.Draw(sheet)

try:
    font = ImageFont.truetype("arial.ttf", 18)
    small_font = ImageFont.truetype("arial.ttf", 14)
except OSError:
    font = ImageFont.load_default()
    small_font = ImageFont.load_default()

missing = []

for index, row in enumerate(selected):
    image_id = int(row["image_id"])
    filename = row["file_name"]
    image_path = image_dir / filename

    x = (index % columns) * cell_w
    y = (index // columns) * cell_h

    draw.text((x + 10, y + 5), f"ID: {image_id}", fill="black", font=font)
    draw.text(
        (x + 10, y + 30),
        f'Paragraphs: {row["paragraphs"]} | Text boxes: {row["text_boxes"]}',
        fill="black",
        font=small_font
    )

    if not image_path.exists():
        missing.append((image_id, str(image_path)))
        draw.text((x + 10, y + 100), "IMAGE NOT FOUND", fill="red", font=font)
        continue

    with Image.open(image_path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        original_size = im.size
        im.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)

        px = x + (cell_w - im.width) // 2
        py = y + 55 + (thumb_h - im.height) // 2
        sheet.paste(im, (px, py))

    draw.text(
        (x + 10, y + 480),
        f"{original_size[0]} x {original_size[1]}",
        fill="black",
        font=small_font
    )

output_path.parent.mkdir(parents=True, exist_ok=True)
sheet.save(output_path, optimize=True)

print("Selected records:", len(selected))
print("Images found:", len(selected) - len(missing))
print("Images missing:", len(missing))

for image_id, path in missing:
    print(f"MISSING ID {image_id}: {path}")

print("\nContact sheet saved:", output_path)
