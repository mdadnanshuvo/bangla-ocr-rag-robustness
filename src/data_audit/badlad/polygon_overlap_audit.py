
import json
import csv
from pathlib import Path
from collections import defaultdict

from shapely.geometry import Polygon
from shapely.validation import explain_validity

# --------------------------------------------------
# PATHS
# --------------------------------------------------

COCO_JSON = Path(
    r"D:\RAG Research\archive\badlad-train-coco.json"
)

OUTPUT_DIR = Path(
    r"D:\RAG Research\audit_reports"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_CSV = OUTPUT_DIR / "polygon_overlap_audit.csv"

# Focus on images with reported paragraph/text_box
# bounding-box intersections.
TARGET_IMAGE_IDS = {819, 9012, 8024, 2848}

CATEGORY_NAMES = {
    0: "paragraph",
    1: "text_box",
    2: "image",
    3: "table"
}


# --------------------------------------------------
# POLYGON CONSTRUCTION
# --------------------------------------------------

def build_polygons(segmentation):
    """
    Convert COCO polygon segmentation into Shapely polygons.

    A segmentation may contain multiple polygon components.
    Invalid geometries are repaired for measurement, but
    original coordinates are never modified.
    """

    polygons = []

    if not isinstance(segmentation, list):
        return polygons

    for coordinates in segmentation:

        if not isinstance(coordinates, list):
            continue

        if len(coordinates) < 6 or len(coordinates) % 2 != 0:
            continue

        points = [
            (coordinates[i], coordinates[i + 1])
            for i in range(0, len(coordinates), 2)
        ]

        try:
            polygon = Polygon(points)

            if polygon.is_empty:
                continue

            original_validity = polygon.is_valid
            validity_reason = explain_validity(polygon)

            if not original_validity:
                polygon = polygon.buffer(0)

            if polygon.is_empty:
                continue

            if polygon.geom_type == "Polygon":
                polygons.append(
                    (polygon, original_validity, validity_reason)
                )

            elif polygon.geom_type == "MultiPolygon":
                for part in polygon.geoms:
                    polygons.append(
                        (part, original_validity, validity_reason)
                    )

        except Exception:
            continue

    return polygons


# --------------------------------------------------
# LOAD COCO DATA
# --------------------------------------------------

print("Loading COCO annotations...")

with open(COCO_JSON, "r", encoding="utf-8") as file:
    coco = json.load(file)

images = {
    image["id"]: image
    for image in coco["images"]
}

annotations_by_image = defaultdict(list)

for annotation in coco["annotations"]:

    image_id = annotation["image_id"]

    if image_id in TARGET_IMAGE_IDS:
        annotations_by_image[image_id].append(annotation)

print("Target images:", len(TARGET_IMAGE_IDS))


# --------------------------------------------------
# POLYGON OVERLAP ANALYSIS
# --------------------------------------------------

results = []

for image_id in sorted(TARGET_IMAGE_IDS):

    print(f"\nProcessing image {image_id}...")

    annotations = annotations_by_image[image_id]

    polygons_by_annotation = {}

    for annotation in annotations:

        polygons = build_polygons(
            annotation.get("segmentation", [])
        )

        polygons_by_annotation[annotation["id"]] = {
            "annotation": annotation,
            "polygons": polygons
        }

    paragraph_annotations = [
        item for item in polygons_by_annotation.values()
        if item["annotation"]["category_id"] == 0
    ]

    textbox_annotations = [
        item for item in polygons_by_annotation.values()
        if item["annotation"]["category_id"] == 1
    ]

    pair_count = 0

    for paragraph in paragraph_annotations:

        for textbox in textbox_annotations:

            paragraph_annotation = paragraph["annotation"]
            textbox_annotation = textbox["annotation"]

            for p_index, (p_polygon, p_valid, p_reason) in enumerate(
                paragraph["polygons"]
            ):

                for t_index, (t_polygon, t_valid, t_reason) in enumerate(
                    textbox["polygons"]
                ):

                    if not p_polygon.intersects(t_polygon):
                        continue

                    intersection_area = p_polygon.intersection(
                        t_polygon
                    ).area

                    if intersection_area <= 0:
                        continue

                    union_area = p_polygon.union(
                        t_polygon
                    ).area

                    smaller_area = min(
                        p_polygon.area,
                        t_polygon.area
                    )

                    iou = (
                        intersection_area / union_area
                        if union_area > 0 else 0
                    )

                    ios = (
                        intersection_area / smaller_area
                        if smaller_area > 0 else 0
                    )

                    paragraph_contains_textbox = (
                        p_polygon.covers(t_polygon)
                    )

                    textbox_contains_paragraph = (
                        t_polygon.covers(p_polygon)
                    )

                    pair_count += 1

                    results.append({
                        "image_id": image_id,
                        "paragraph_annotation_id":
                            paragraph_annotation["id"],
                        "textbox_annotation_id":
                            textbox_annotation["id"],
                        "paragraph_polygon_index": p_index,
                        "textbox_polygon_index": t_index,
                        "paragraph_area": p_polygon.area,
                        "textbox_area": t_polygon.area,
                        "intersection_area": intersection_area,
                        "polygon_iou": iou,
                        "intersection_over_smaller_area": ios,
                        "paragraph_contains_textbox":
                            paragraph_contains_textbox,
                        "textbox_contains_paragraph":
                            textbox_contains_paragraph,
                        "paragraph_polygon_valid": p_valid,
                        "textbox_polygon_valid": t_valid,
                        "paragraph_validity_reason": p_reason,
                        "textbox_validity_reason": t_reason
                    })

    print("Positive-area polygon intersections:", pair_count)


# --------------------------------------------------
# SAVE RESULTS
# --------------------------------------------------

fieldnames = [
    "image_id",
    "paragraph_annotation_id",
    "textbox_annotation_id",
    "paragraph_polygon_index",
    "textbox_polygon_index",
    "paragraph_area",
    "textbox_area",
    "intersection_area",
    "polygon_iou",
    "intersection_over_smaller_area",
    "paragraph_contains_textbox",
    "textbox_contains_paragraph",
    "paragraph_polygon_valid",
    "textbox_polygon_valid",
    "paragraph_validity_reason",
    "textbox_validity_reason"
]

with open(
    OUTPUT_CSV,
    "w",
    newline="",
    encoding="utf-8-sig"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames
    )

    writer.writeheader()
    writer.writerows(results)


# --------------------------------------------------
# SUMMARY
# --------------------------------------------------

print("\n" + "=" * 55)
print("POLYGON OVERLAP AUDIT COMPLETED")
print("=" * 55)

print("Positive-area intersections:", len(results))
print("Output:", OUTPUT_CSV)

for image_id in sorted(TARGET_IMAGE_IDS):

    count = sum(
        1 for row in results
        if row["image_id"] == image_id
    )

    print(f"Image {image_id}: {count} intersections")
