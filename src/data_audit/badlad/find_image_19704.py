import json
from pathlib import Path

metadata_file = Path("data/metadata/badlad-train-coco.json")

if not metadata_file.exists():
    raise FileNotFoundError(
        f"Metadata file not found: {metadata_file.resolve()}"
    )

with metadata_file.open("r", encoding="utf-8") as file:
    data = json.load(file)

print("Searching BaDLAD image metadata...\n")

matches = []

for image in data.get("images", []):
    image_id = str(image.get("id", ""))
    filename = Path(image.get("file_name", "")).stem

    if image_id == "19704" or filename == "19704":
        matches.append(image)

if matches:
    for item in matches:
        print("MATCH FOUND:")
        print(json.dumps(item, ensure_ascii=False, indent=4))
else:
    print("No image matched ID or filename 19704.")

print(f"\nTotal matches: {len(matches)}")
print(f"Total images in metadata: {len(data.get('images', []))}")