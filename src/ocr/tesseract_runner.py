import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import PIL
import pytesseract
from PIL import Image
from pytesseract import Output


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def sha256_file(file_path: Path) -> str:
    """Calculate the SHA-256 checksum of a file."""
    digest = hashlib.sha256()

    with file_path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def load_config(config_path: Path) -> dict:
    """Load the experiment configuration."""
    with config_path.open("r", encoding="utf-8-sig") as file:
        return json.load(file)


def run_ocr(config: dict) -> dict:
    """Run OCR and save raw text, word-level TSV, and metadata."""

    image_path = PROJECT_ROOT / config["image_path"]
    output_dir = PROJECT_ROOT / config["output_directory"]

    if not image_path.is_file():
        raise FileNotFoundError(f"Source image not found: {image_path}")

    output_dir.mkdir(parents=True, exist_ok=True)

    language = config["language"]
    psm = int(config["page_segmentation_mode"])
    tesseract_config = f"--psm {psm}"

    image_id = str(config["image_id"])

    print(f"Processing image ID: {image_id}")
    print(f"Source: {image_path.name}")
    print(f"Language: {language}")
    print(f"Page segmentation mode: {psm}")

    start_time = time.perf_counter()

    with Image.open(image_path) as image:
        image.load()

        image_width, image_height = image.size
        image_format = image.format
        image_mode = image.mode

        if config.get("save_text", True):
            raw_text = pytesseract.image_to_string(
                image,
                lang=language,
                config=tesseract_config
            )

            text_path = output_dir / f"{image_id}_raw.txt"
            text_path.write_text(raw_text, encoding="utf-8")

        if config.get("save_word_data", True):
            tsv_data = pytesseract.image_to_data(
                image,
                lang=language,
                config=tesseract_config,
                output_type=Output.STRING
            )

            tsv_path = output_dir / f"{image_id}_words.tsv"
            tsv_path.write_text(tsv_data, encoding="utf-8")

    elapsed_seconds = time.perf_counter() - start_time

    metadata = {
        "experiment_name": config["experiment_name"],
        "image_id": image_id,
        "source_image": config["image_path"],
        "source_filename": image_path.name,
        "image_dimensions": {
            "width": image_width,
            "height": image_height
        },
        "image_format": image_format,
        "image_mode": image_mode,
        "image_sha256": sha256_file(image_path),
        "ocr_engine": config["ocr_engine"],
        "tesseract_version": str(pytesseract.get_tesseract_version()),
        "pytesseract_version": pytesseract.__version__,
        "pillow_version": PIL.__version__,
        "language": language,
        "page_segmentation_mode": psm,
        "tesseract_config": tesseract_config,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "processing_time_seconds": round(elapsed_seconds, 3),
        "outputs": {
            "raw_text": f"{image_id}_raw.txt" if config.get("save_text", True) else None,
            "word_data": f"{image_id}_words.tsv" if config.get("save_word_data", True) else None
        }
    }

    if config.get("save_metadata", True):
        metadata_path = output_dir / f"{image_id}_metadata.json"
        metadata_path.write_text(
            json.dumps(metadata, indent=4, ensure_ascii=False),
            encoding="utf-8"
        )

    print("\nOCR processing completed.")
    print(f"Image dimensions: {image_width} x {image_height}")
    print(f"Processing time: {elapsed_seconds:.3f} seconds")
    print(f"Output directory: {output_dir}")

    for output_name in metadata["outputs"].values():
        if output_name:
            print(f"Saved: {output_name}")

    if config.get("save_metadata", True):
        print(f"Saved: {image_id}_metadata.json")

    return metadata


def main():
    parser = argparse.ArgumentParser(
        description="Run reproducible Tesseract OCR using a JSON configuration."
    )

    parser.add_argument(
        "--config",
        default="configs/ocr/pilot.json",
        help="Path to the OCR configuration JSON file."
    )

    args = parser.parse_args()

    config_path = Path(args.config)

    if not config_path.is_absolute():
        config_path = PROJECT_ROOT / config_path

    if not config_path.is_file():
        raise FileNotFoundError(f"Configuration not found: {config_path}")

    config = load_config(config_path)
    run_ocr(config)


if __name__ == "__main__":
    main()
