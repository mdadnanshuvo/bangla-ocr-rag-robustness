import csv
import json
from collections import defaultdict
from pathlib import Path

from shapely.geometry import Polygon, box
from shapely.ops import unary_union

IMAGE_ID = 19704

COCO_PATH = Path("data/metadata/badlad-train-coco.json")
TSV_PATH = Path("results/ocr_pilot/19704_words.tsv")
OUTPUT_DIR = Path("results/ocr_pilot/polygon_structural_19704")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def build_reference_geometry(segmentation):
    polygons = []

    for coordinates in segmentation:
        if not isinstance(coordinates, list) or len(coordinates) < 6:
            continue

        points = list(zip(coordinates[0::2], coordinates[1::2]))
        polygon = Polygon(points)

        if not polygon.is_valid:
            polygon = polygon.buffer(0)

        if not polygon.is_empty and polygon.area > 0:
            polygons.append(polygon)

    return unary_union(polygons) if polygons else None


print("Loading BaDLAD annotations...")

coco = json.loads(COCO_PATH.read_text(encoding="utf-8"))

annotations = [
    ann for ann in coco["annotations"]
    if ann["image_id"] == IMAGE_ID and ann["category_id"] == 0
]

reference = {}

for ann in annotations:
    geometry = build_reference_geometry(ann.get("segmentation", []))

    if geometry is not None:
        reference[ann["id"]] = geometry

print("Reference paragraph polygons:", len(reference))


print("\nLoading Tesseract word-level TSV...")

groups = defaultdict(list)

with TSV_PATH.open("r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(
        file,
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

        left = int(row["left"])
        top = int(row["top"])
        right = left + int(row["width"])
        bottom = top + int(row["height"])

        groups[key].append({
            "text": row["text"],
            "bbox": [left, top, right, bottom],
            "confidence": float(row["conf"])
        })


lines = []

for key, words in sorted(groups.items()):
    left = min(w["bbox"][0] for w in words)
    top = min(w["bbox"][1] for w in words)
    right = max(w["bbox"][2] for w in words)
    bottom = max(w["bbox"][3] for w in words)

    lines.append({
        "block": key[0],
        "paragraph": key[1],
        "line": key[2],
        "text": " ".join(w["text"] for w in words),
        "bbox": [left, top, right, bottom],
        "geometry": box(left, top, right, bottom)
    })

print("OCR lines:", len(lines))


print("\nCalculating line-to-reference polygon intersections...")

line_matches = []

for line in lines:
    line_geometry = line["geometry"]

    for annotation_id, ref_geometry in reference.items():
        intersection = line_geometry.intersection(ref_geometry)

        if intersection.is_empty or intersection.area <= 0:
            continue

        line_matches.append({
            "annotation_id": annotation_id,
            "block": line["block"],
            "paragraph": line["paragraph"],
            "line": line["line"],
            "text": line["text"],
            "intersection_area": intersection.area,
            "line_coverage": intersection.area / line_geometry.area,
            "reference_coverage": intersection.area / ref_geometry.area
        })


print("Positive-area line matches:", len(line_matches))


print("\nCalculating OCR paragraph-to-reference polygon intersections...")

ocr_paragraphs = defaultdict(list)

for line in lines:
    key = (line["block"], line["paragraph"])
    ocr_paragraphs[key].append(line["geometry"])

paragraph_matches = []

for (block, paragraph), geometries in sorted(ocr_paragraphs.items()):
    ocr_geometry = unary_union(geometries)

    for annotation_id, ref_geometry in reference.items():
        intersection = ocr_geometry.intersection(ref_geometry)

        if intersection.is_empty or intersection.area <= 0:
            continue

        paragraph_matches.append({
            "annotation_id": annotation_id,
            "block": block,
            "paragraph": paragraph,
            "intersection_area": intersection.area,
            "ocr_paragraph_coverage": intersection.area / ocr_geometry.area,
            "reference_coverage": intersection.area / ref_geometry.area,
            "matched_line_count": sum(
                1 for item in line_matches
                if item["annotation_id"] == annotation_id
                and item["block"] == block
                and item["paragraph"] == paragraph
            )
        })


result = {
    "image_id": IMAGE_ID,
    "method": (
        "Shapely polygon intersection between BaDLAD paragraph "
        "segmentation and unions of Tesseract word-derived line "
        "rectangles. No matching threshold applied."
    ),
    "reference_paragraph_count": len(reference),
    "ocr_line_count": len(lines),
    "ocr_paragraph_count": len(ocr_paragraphs),
    "line_matches": line_matches,
    "paragraph_matches": paragraph_matches
}

output_path = OUTPUT_DIR / "polygon_structural_comparison_19704.json"

output_path.write_text(
    json.dumps(result, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("\n" + "=" * 55)
print("POLYGON STRUCTURAL COMPARISON COMPLETED")
print("=" * 55)
print("Reference paragraphs:", len(reference))
print("OCR lines:", len(lines))
print("OCR paragraphs:", len(ocr_paragraphs))
print("Line matches:", len(line_matches))
print("Paragraph matches:", len(paragraph_matches))
print("Output:", output_path)

print("\nPARAGRAPH-LEVEL MATCHES")

for item in paragraph_matches:
    print(
        f"GT {item['annotation_id']} <-> "
        f"Block {item['block']}, Paragraph {item['paragraph']} | "
        f"GT coverage: {item['reference_coverage']:.3f} | "
        f"OCR coverage: {item['ocr_paragraph_coverage']:.3f} | "
        f"Lines: {item['matched_line_count']}"
    )
