
from pathlib import Path
from collections import Counter

ROOT = Path(r"D:\RAG Research\archive")

extensions = Counter()
non_image_files = []

print("Inspecting BaDLAD archive...\n")

for path in ROOT.rglob("*"):
    if path.is_file():
        ext = path.suffix.lower()
        extensions[ext or "[no extension]"] += 1

        if ext not in [".png", ".jpg", ".jpeg"]:
            non_image_files.append(path)

print("FILE EXTENSION SUMMARY")
for ext, count in extensions.most_common():
    print(f"{ext}: {count}")

print("\nNON-IMAGE FILES")
for path in non_image_files[:100]:
    print(path.relative_to(ROOT))

print("\nTotal non-image files:", len(non_image_files))
