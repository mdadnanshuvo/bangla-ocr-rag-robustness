
import json
from pathlib import Path

json_path = Path(
    r"D:\RAG Research\archive\badlad-train-coco.json"
)

print("Reading COCO annotation file...")

with open(json_path, "r", encoding="utf-8") as file:
    data = json.load(file)

print("\nLICENSE INFORMATION")
print("=" * 50)

licenses = data.get("licenses", [])

if not licenses:
    print("No license information found in the JSON.")
else:
    for license_info in licenses:
        for key, value in license_info.items():
            print(f"{key}: {value}")
        print("-" * 50)

print("\nDATASET INFORMATION")
print("=" * 50)

info = data.get("info", {})
for key, value in info.items():
    print(f"{key}: {value}")
