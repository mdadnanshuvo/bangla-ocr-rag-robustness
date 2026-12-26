
"""
Validate the 30 selected BaDLAD images against COCO metadata.

Checks:
1. Audit manifest integrity and duplicate image IDs.
2. Image IDs and filenames against COCO metadata.
3. Original image file existence.
4. Actual image dimensions against COCO metadata.
5. Annotation category counts.
6. Bounding box validity and image boundaries.
7. Polygon segmentation validity and image boundaries.

Outputs:
    audit_reports/selected_image_validation/
        selected_image_validation.csv
        annotation_validation_issues.csv
        validation_summary.json

This script does not modify source images or annotations.
"""

import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image


# ---------------------------------------------------------
# 1. PROJECT CONFIGURATION
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[3]

COCO_PATH = (
    PROJECT_ROOT
    / "data"
    / "metadata"
    / "badlad-train-coco.json"
)

MANIFEST_PATH = (
    PROJECT_ROOT
    / "audit_reports"
    / "sample_audit_30"
    / "audit_review_log.csv"
)

IMAGE_DIR = (
    PROJECT_ROOT
    / "archive"
    / "badlad_train"
    / "badlad_train"
)
OUTPUT_DIR = (
    PROJECT_ROOT
    / "audit_reports"
    / "selected_image_validation"
)

IMAGE_REPORT = OUTPUT_DIR / "selected_image_validation.csv"
ISSUES_REPORT = OUTPUT_DIR / "annotation_validation_issues.csv"
SUMMARY_REPORT = OUTPUT_DIR / "validation_summary.json"

# Small tolerance for floating-point annotation coordinates.
COORDINATE_TOLERANCE = 1.0


# ---------------------------------------------------------
# 2. GENERAL HELPERS
# ---------------------------------------------------------

def is_finite_number(value):
    """Return True if a value is a finite numeric value."""

    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def inside_image(x, y, width, height):
    """Check whether a coordinate lies within image boundaries."""

    tolerance = COORDINATE_TOLERANCE

    return (
        -tolerance <= x <= width + tolerance
        and -tolerance <= y <= height + tolerance
    )


def load_json(path):
    """Load a JSON file."""

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def write_csv(path, rows, fieldnames):
    """Write a CSV report."""

    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            extrasaction="ignore",
        )
        writer.writeheader()
        writer.writerows(rows)


# ---------------------------------------------------------
# 3. LOAD DATA
# ---------------------------------------------------------

def load_inputs():

    required_paths = [
        COCO_PATH,
        MANIFEST_PATH,
        IMAGE_DIR,
    ]

    for path in required_paths:
        if not path.exists():
            raise FileNotFoundError(
                f"Required project path does not exist: {path}"
            )

    coco = load_json(COCO_PATH)

    with MANIFEST_PATH.open(
        "r",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        manifest = list(csv.DictReader(file))

    images_by_id = {
        image["id"]: image
        for image in coco["images"]
    }

    categories_by_id = {
        category["id"]: category["name"]
        for category in coco["categories"]
    }

    annotations_by_image = defaultdict(list)

    for annotation in coco["annotations"]:
        annotations_by_image[annotation["image_id"]].append(
            annotation
        )

    return (
        coco,
        manifest,
        images_by_id,
        categories_by_id,
        annotations_by_image,
    )


# ---------------------------------------------------------
# 4. VALIDATE BOUNDING BOXES
# ---------------------------------------------------------

def validate_bbox(annotation, image_width, image_height):

    bbox = annotation.get("bbox")

    if not isinstance(bbox, list) or len(bbox) != 4:
        return ["invalid_bbox_format"]

    if not all(is_finite_number(value) for value in bbox):
        return ["non_finite_bbox_value"]

    x, y, box_width, box_height = bbox

    issues = []

    if box_width <= 0 or box_height <= 0:
        issues.append("non_positive_bbox_size")

    if x < -COORDINATE_TOLERANCE:
        issues.append("bbox_x_out_of_bounds")

    if y < -COORDINATE_TOLERANCE:
        issues.append("bbox_y_out_of_bounds")

    if x + box_width > image_width + COORDINATE_TOLERANCE:
        issues.append("bbox_exceeds_image_width")

    if y + box_height > image_height + COORDINATE_TOLERANCE:
        issues.append("bbox_exceeds_image_height")

    return issues


# ---------------------------------------------------------
# 5. VALIDATE POLYGON SEGMENTATIONS
# ---------------------------------------------------------

def validate_segmentation(annotation, image_width, image_height):

    segmentation = annotation.get("segmentation")

    if not isinstance(segmentation, list) or not segmentation:
        return ["missing_or_invalid_segmentation"]

    issues = []

    for polygon_index, polygon in enumerate(segmentation):

        if not isinstance(polygon, list):
            issues.append(
                f"polygon_{polygon_index}_invalid_format"
            )
            continue

        if len(polygon) < 6 or len(polygon) % 2 != 0:
            issues.append(
                f"polygon_{polygon_index}_invalid_coordinate_count"
            )
            continue

        if not all(is_finite_number(value) for value in polygon):
            issues.append(
                f"polygon_{polygon_index}_non_finite_coordinate"
            )
            continue

        coordinates = list(zip(polygon[0::2], polygon[1::2]))

        for x, y in coordinates:

            if not inside_image(
                x,
                y,
                image_width,
                image_height,
            ):
                issues.append(
                    f"polygon_{polygon_index}_out_of_bounds"
                )
                break

    return issues


# ---------------------------------------------------------
# 6. VALIDATE INDIVIDUAL ANNOTATIONS
# ---------------------------------------------------------

def validate_annotation(
    annotation,
    image_width,
    image_height,
    categories_by_id,
):

    issues = []

    annotation_id = annotation.get("id")
    category_id = annotation.get("category_id")

    if category_id not in categories_by_id:
        issues.append("unknown_category_id")

    issues.extend(
        validate_bbox(
            annotation,
            image_width,
            image_height,
        )
    )

    issues.extend(
        validate_segmentation(
            annotation,
            image_width,
            image_height,
        )
    )

    issue_rows = [
        {
            "annotation_id": annotation_id,
            "category_id": category_id,
            "category_name": categories_by_id.get(
                category_id,
                "unknown",
            ),
            "image_id": annotation.get("image_id"),
            "issue": issue,
        }
        for issue in issues
    ]

    return issue_rows


# ---------------------------------------------------------
# 7. VALIDATE SELECTED IMAGES
# ---------------------------------------------------------

def validate_selected_images():

    (
        coco,
        manifest,
        images_by_id,
        categories_by_id,
        annotations_by_image,
    ) = load_inputs()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    image_report_rows = []
    annotation_issue_rows = []

    seen_image_ids = set()
    duplicate_image_ids = []

    total_annotations = 0
    total_validated_annotations = 0
    total_missing_images = 0
    total_dimension_mismatches = 0

    for row in manifest:

        image_id = int(row["image_id"])

        print(
            f"Validating sample "
            f"{row['sample_number']}/"
            f"{len(manifest)}: image ID {image_id}"
        )

        image_issues = []

        # Check duplicate image IDs in manifest.
        if image_id in seen_image_ids:
            duplicate_image_ids.append(image_id)
            image_issues.append("duplicate_manifest_image_id")

        seen_image_ids.add(image_id)

        # Match image ID against COCO metadata.
        image_metadata = images_by_id.get(image_id)

        if image_metadata is None:

            image_report_rows.append({
                "sample_number": row["sample_number"],
                "image_id": image_id,
                "filename": row["original_filename"],
                "file_exists": False,
                "metadata_found": False,
                "dimension_match": False,
                "actual_width": "",
                "actual_height": "",
                "annotation_count": 0,
                "paragraph_count": 0,
                "text_box_count": 0,
                "image_count": 0,
                "table_count": 0,
                "annotation_issues": 0,
                "validation_status": "FAILED",
                "issues": "image_id_not_found_in_coco",
            })

            total_missing_images += 1
            continue

        filename = image_metadata["file_name"]

        # Compare manifest filename with COCO filename.
        if filename != row["original_filename"]:
            image_issues.append("filename_mismatch")

        image_path = IMAGE_DIR / filename

        # Check source image existence.
        if not image_path.is_file():

            total_missing_images += 1
            image_issues.append("source_image_missing")

            image_report_rows.append({
                "sample_number": row["sample_number"],
                "image_id": image_id,
                "filename": filename,
                "file_exists": False,
                "metadata_found": True,
                "dimension_match": False,
                "actual_width": "",
                "actual_height": "",
                "annotation_count": 0,
                "paragraph_count": 0,
                "text_box_count": 0,
                "image_count": 0,
                "table_count": 0,
                "annotation_issues": 0,
                "validation_status": "FAILED",
                "issues": "; ".join(image_issues),
            })

            continue

        # Verify actual image dimensions.
        try:

            with Image.open(image_path) as image:
                actual_width, actual_height = image.size
                image.verify()

            expected_width = image_metadata["width"]
            expected_height = image_metadata["height"]

            dimension_match = (
                actual_width == expected_width
                and actual_height == expected_height
            )

            if not dimension_match:

                total_dimension_mismatches += 1
                image_issues.append("dimension_mismatch")

            # Annotation counts by category.
            annotations = annotations_by_image.get(
                image_id,
                [],
            )

            category_counts = Counter(
                categories_by_id.get(
                    annotation["category_id"],
                    "unknown",
                )
                for annotation in annotations
            )

            total_annotations += len(annotations)

            # Validate annotations.
            image_annotation_issues = []

            for annotation in annotations:

                issues = validate_annotation(
                    annotation,
                    expected_width,
                    expected_height,
                    categories_by_id,
                )

                image_annotation_issues.extend(issues)

            annotation_issue_rows.extend(
                image_annotation_issues
            )

            total_validated_annotations += len(annotations)

            if image_annotation_issues:
                image_issues.append("annotation_validation_issues")

            image_status = (
                "PASS"
                if not image_issues
                else "REVIEW_REQUIRED"
            )

            image_report_rows.append({

                "sample_number": row["sample_number"],
                "image_id": image_id,
                "filename": filename,
                "file_exists": True,
                "metadata_found": True,
                "dimension_match": dimension_match,
                "actual_width": actual_width,
                "actual_height": actual_height,
                "annotation_count": len(annotations),
                "paragraph_count": category_counts["paragraph"],
                "text_box_count": category_counts["text_box"],
                "image_count": category_counts["image"],
                "table_count": category_counts["table"],
                "annotation_issues": len(
                    image_annotation_issues
                ),
                "validation_status": image_status,
                "issues": "; ".join(image_issues),
            })

        except Exception as error:

            image_issues.append(
                f"image_read_error: {type(error).__name__}: {error}"
            )

            image_report_rows.append({
                "sample_number": row["sample_number"],
                "image_id": image_id,
                "filename": filename,
                "file_exists": True,
                "metadata_found": True,
                "dimension_match": False,
                "actual_width": "",
                "actual_height": "",
                "annotation_count": 0,
                "paragraph_count": 0,
                "text_box_count": 0,
                "image_count": 0,
                "table_count": 0,
                "annotation_issues": 0,
                "validation_status": "FAILED",
                "issues": "; ".join(image_issues),
            })

    # -----------------------------------------------------
    # 8. WRITE CSV REPORTS
    # -----------------------------------------------------

    image_fields = [
        "sample_number",
        "image_id",
        "filename",
        "file_exists",
        "metadata_found",
        "dimension_match",
        "actual_width",
        "actual_height",
        "annotation_count",
        "paragraph_count",
        "text_box_count",
        "image_count",
        "table_count",
        "annotation_issues",
        "validation_status",
        "issues",
    ]

    issue_fields = [
        "annotation_id",
        "category_id",
        "category_name",
        "image_id",
        "issue",
    ]

    write_csv(
        IMAGE_REPORT,
        image_report_rows,
        image_fields,
    )

    write_csv(
        ISSUES_REPORT,
        annotation_issue_rows,
        issue_fields,
    )

    # -----------------------------------------------------
    # 9. GENERATE SUMMARY
    # -----------------------------------------------------

    status_counts = Counter(
        row["validation_status"]
        for row in image_report_rows
    )

    summary = {

        "project": "Bangla OCR RAG Robustness",

        "dataset": "BaDLAD",

        "manifest": str(
            MANIFEST_PATH.relative_to(PROJECT_ROOT)
        ),

        "total_selected_images": len(manifest),

        "total_validated_images": len(image_report_rows),

        "total_annotations": total_annotations,

        "total_validated_annotations": (
            total_validated_annotations
        ),

        "missing_images": total_missing_images,

        "dimension_mismatches": (
            total_dimension_mismatches
        ),

        "duplicate_manifest_image_ids": (
            duplicate_image_ids
        ),

        "image_status_counts": dict(status_counts),

        "annotation_validation_issues": len(
            annotation_issue_rows
        ),

        "reports": {
            "image_report": str(
                IMAGE_REPORT.relative_to(PROJECT_ROOT)
            ),
            "annotation_issues": str(
                ISSUES_REPORT.relative_to(PROJECT_ROOT)
            ),
        },
    }

    with SUMMARY_REPORT.open(
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            summary,
            file,
            indent=4,
            ensure_ascii=False,
        )

    # -----------------------------------------------------
    # 10. PRINT FINAL SUMMARY
    # -----------------------------------------------------

    print("\n" + "=" * 60)
    print("BaDLAD SELECTED IMAGE VALIDATION SUMMARY")
    print("=" * 60)

    print("Selected images:", len(manifest))
    print("Validated image records:", len(image_report_rows))
    print("Total annotations:", total_annotations)

    print("Missing images:", total_missing_images)

    print(
        "Dimension mismatches:",
        total_dimension_mismatches,
    )

    print(
        "Annotation validation issues:",
        len(annotation_issue_rows),
    )

    print("Duplicate image IDs:", duplicate_image_ids)

    print("\nImage status:")

    for status, count in status_counts.items():
        print(f"  {status}: {count}")

    print("\nReports saved to:")
    print(OUTPUT_DIR)

    print("=" * 60)


# ---------------------------------------------------------
# 11. ENTRY POINT
# ---------------------------------------------------------

if __name__ == "__main__":
    validate_selected_images()
