
from pathlib import Path
from PIL import Image
from collections import Counter
import random
import statistics

ROOT = Path(r"D:\RAG Research\archive\badlad_train\badlad_train")

files = list(ROOT.glob("*.png"))

print("Total images:", len(files))

widths = []
heights = []
modes = Counter()
sizes = []

for file in files:
    try:
        with Image.open(file) as img:
            width, height = img.size

            widths.append(width)
            heights.append(height)
            modes[img.mode] += 1

        sizes.append(file.stat().st_size)

    except Exception as e:
        print("Error:", file.name, e)

print("\nIMAGE DIMENSIONS")
print("Width min/max:", min(widths), max(widths))
print("Height min/max:", min(heights), max(heights))
print("Median width:", statistics.median(widths))
print("Median height:", statistics.median(heights))

print("\nCOLOR MODES")
for mode, count in modes.items():
    print(mode, count)

print("\nFILE SIZE")
print("Average MB:", round(statistics.mean(sizes) / 1048576, 3))
print("Total MB:", round(sum(sizes) / 1048576, 2))

print("\n10 RANDOM IMAGE SAMPLES")
for file in random.sample(files, min(10, len(files))):
    with Image.open(file) as img:
        print(file.name, img.size, img.mode)
