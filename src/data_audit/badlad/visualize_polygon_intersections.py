
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Polygon
from shapely.ops import unary_union

# ============================================================
# CONFIGURATION
# ============================================================

JSON_PATH = Path(r"D:\RAG Research\archive\badlad-train-coco.json")

IMAGE_ROOT = Path(r"D:\RAG Research\archive\badlad_train")

OUTPUT_DIR = Path(r"D:\RAG Research\audit_reports\polygon_visuals")

TARGETS = {
    8024: {
        "paragraph": [249010, 249011, 249012],
        "textbox": [249013, 249015, 249017],
    },
    9012: {
        "paragraph": [263713, 263714],
        "textbox": [263718],
    },
}

# Colours: RGBA
PARAGRAPH_COLOR = (255, 40, 40, 65)
TEXTBOX_COLOR = (30, 100, 255, 85)
INTERSECTION_COLOR = (255, 220, 0, 175)

PARAGRAPH_OUTLINE = (220, 0, 0, 255)
TEXTBOX_OUTLINE = (0, 65, 220, 255)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# LOAD DATA
# ============================================================

print("Loading COCO annotations...")

with open(JSON_PATH, "r", encoding="utf-8") as f:
    coco = json.load(f)

images = {img["id"]: img for img in coco["images"]}
annotations = coco["annotations"]

annotation_lookup = {
    ann["id"]: ann for ann in annotations
}

print(f"Images loaded: {len(images)}")
print(f"Annotations loaded: {len(annotations)}")


# ============================================================
# IMAGE RESOLUTION
# ============================================================

def resolve_image(file_name):
    candidate = IMAGE_ROOT / file_name

    if candidate.exists():
        return candidate

    matches = list(IMAGE_ROOT.rglob(Path(file_name).name))

    if matches:
        return matches[0]

    raise FileNotFoundError(
        f"Image not found: {file_name}"
    )


# ============================================================
# POLYGON EXTRACTION
# ============================================================

def extract_geometry(annotation):
    segmentation = annotation.get("segmentation", [])

    if not isinstance(segmentation, list):
        return None

    polygons = []

    for segment in segmentation:

        if not isinstance(segment, list) or len(segment) < 6:
            continue

        coords = list(zip(segment[0::2], segment[1::2]))

        try:
            polygon = Polygon(coords)

            if not polygon.is_empty and polygon.area > 0:
                if not polygon.is_valid:
                    polygon = polygon.buffer(0)

                if not polygon.is_empty:
                    polygons.append(polygon)

        except Exception as error:
            print(
                f"Polygon error in annotation "
                f"{annotation['id']}: {error}"
            )

    if not polygons:
        return None

    return unary_union(polygons)


# ============================================================
# DRAW GEOMETRY
# ============================================================

def draw_geometry(draw, geometry, fill, outline, width=4):

    if geometry is None or geometry.is_empty:
        return

    if geometry.geom_type == "Polygon":
        geometries = [geometry]

    elif geometry.geom_type in ("MultiPolygon", "GeometryCollection"):
        geometries = [
            g for g in geometry.geoms
            if g.geom_type == "Polygon"
        ]

    else:
        return

    for polygon in geometries:

        exterior = [
            (int(x), int(y))
            for x, y in polygon.exterior.coords
        ]

        draw.polygon(
            exterior,
            fill=fill,
            outline=outline,
            width=width
        )


def add_label(draw, geometry, annotation_id, color):

    if geometry is None or geometry.is_empty:
        return

    point = geometry.representative_point()

    x, y = int(point.x), int(point.y)

    label = str(annotation_id)

    draw.rectangle(
        (x - 5, y - 28, x + 95, y + 3),
        fill=(255, 255, 255, 235)
    )

    draw.text(
        (x, y - 26),
        label,
        fill=color,
        stroke_width=1
    )


# ============================================================
# VISUALIZE EACH TARGET IMAGE
# ============================================================

def visualize_image(image_id, target):

    print(f"\nProcessing image {image_id}...")

    image_info = images[image_id]

    image_path = resolve_image(
        image_info["file_name"]
    )

    original = Image.open(image_path).convert("RGBA")

    print(f"Image: {image_path}")
    print(f"Dimensions: {original.size}")

    overlay = Image.new(
        "RGBA",
        original.size,
        (0, 0, 0, 0)
    )

    draw = ImageDraw.Draw(overlay)

    geometries = {}

    # --------------------------------------------------------
    # Draw paragraph and textbox polygons
    # --------------------------------------------------------

    for category, ids in target.items():

        for annotation_id in ids:

            annotation = annotation_lookup.get(annotation_id)

            if annotation is None:
                print(f"WARNING: Missing annotation {annotation_id}")
                continue

            if annotation["image_id"] != image_id:
                print(f"WARNING: Image ID mismatch: {annotation_id}")
                continue

            geometry = extract_geometry(annotation)

            if geometry is None:
                print(f"WARNING: No polygon for {annotation_id}")
                continue

            geometries[annotation_id] = geometry

            if category == "paragraph":

                draw_geometry(
                    draw,
                    geometry,
                    PARAGRAPH_COLOR,
                    PARAGRAPH_OUTLINE
                )

                add_label(
                    draw,
                    geometry,
                    annotation_id,
                    PARAGRAPH_OUTLINE
                )

            else:

                draw_geometry(
                    draw,
                    geometry,
                    TEXTBOX_COLOR,
                    TEXTBOX_OUTLINE
                )

                add_label(
                    draw,
                    geometry,
                    annotation_id,
                    TEXTBOX_OUTLINE
                )

    # --------------------------------------------------------
    # Highlight actual polygon intersections
    # --------------------------------------------------------

    intersection_draw = ImageDraw.Draw(overlay)

    print("\nIntersection measurements:")

    for paragraph_id in target["paragraph"]:

        for textbox_id in target["textbox"]:

            if paragraph_id not in geometries:
                continue

            if textbox_id not in geometries:
                continue

            paragraph = geometries[paragraph_id]
            textbox = geometries[textbox_id]

            intersection = paragraph.intersection(textbox)

            if intersection.is_empty or intersection.area <= 0:
                continue

            print(
                f"Paragraph {paragraph_id} / "
                f"Textbox {textbox_id}: "
                f"Area = {intersection.area:.3f}"
            )

            draw_geometry(
                intersection_draw,
                intersection,
                INTERSECTION_COLOR,
                (255, 150, 0, 255),
                width=3
            )

    # --------------------------------------------------------
    # Add legend
    # --------------------------------------------------------

    legend = Image.new("RGBA", (original.width, 85), (255, 255, 255, 230))
    legend_draw = ImageDraw.Draw(legend)

    legend_draw.text(
        (15, 8),
        "RED: Paragraph | BLUE: Textbox | YELLOW: Intersection",
        fill=(0, 0, 0, 255)
    )

    combined = Image.alpha_composite(original, overlay)

    combined.alpha_composite(
        legend,
        (0, 0)
    )

    output_path = OUTPUT_DIR / f"polygon_intersections_{image_id}.png"

    combined.convert("RGB").save(output_path)

    print(f"Saved: {output_path}")


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    for image_id, target in TARGETS.items():

        try:
            visualize_image(image_id, target)

        except Exception as error:
            print(
                f"FAILED on image {image_id}: {error}"
            )

    print("\nPolygon visualization completed.")
    print(f"Output directory: {OUTPUT_DIR}")
