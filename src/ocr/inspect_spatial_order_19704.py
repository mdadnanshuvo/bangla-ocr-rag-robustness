import csv
from collections import defaultdict
from pathlib import Path

path = Path("results/ocr_pilot/19704_words.tsv")
lines = defaultdict(list)

with path.open("r", encoding="utf-8-sig", newline="") as f:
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
            int(row["par_num"]),
            int(row["line_num"])
        )

        lines[key].append({
            "word_num": int(row["word_num"]),
            "text": row["text"],
            "left": int(row["left"]),
            "top": int(row["top"]),
            "width": int(row["width"]),
            "height": int(row["height"]),
            "conf": float(row["conf"])
        })

print("=" * 75)
print("SPATIAL READING ORDER REPORT — IMAGE 19704")
print("=" * 75)
print("Unique OCR lines:", len(lines))
print("Total OCR words:", sum(len(group) for group in lines.values()))
print("OCR blocks:", len(set(key[0] for key in lines)))

current_block = None

for key in sorted(lines):
    block, paragraph, line_num = key
    words = sorted(lines[key], key=lambda w: w["word_num"])

    if block != current_block:
        current_block = block

        all_words = [
            word
            for k, group in lines.items()
            if k[0] == block
            for word in group
        ]

        x1 = min(w["left"] for w in all_words)
        y1 = min(w["top"] for w in all_words)
        x2 = max(w["left"] + w["width"] for w in all_words)
        y2 = max(w["top"] + w["height"] for w in all_words)

        print(f"\nBLOCK {block}")
        print(f"Bounding box: x={x1}, y={y1}, w={x2-x1}, h={y2-y1}")

    text = " ".join(w["text"] for w in words)
    avg_conf = sum(w["conf"] for w in words) / len(words)

    line_left = min(w["left"] for w in words)
    line_top = min(w["top"] for w in words)

    print(
        f"  Paragraph {paragraph}, Line {line_num} | "
        f"x={line_left}, y={line_top} | "
        f"avg_conf={avg_conf:.2f} | {text}"
    )
