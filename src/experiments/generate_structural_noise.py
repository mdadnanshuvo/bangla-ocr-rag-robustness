import argparse
import hashlib
import json
import random
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REFERENCE_PATH = PROJECT_ROOT / "data/ground_truth/19704_reference.txt"
OUTPUT_DIR = PROJECT_ROOT / "results/controlled_noise/structural_level"

SEED = 42

CONDITIONS = {
    "00_baseline": {"merge": 0, "split": 0},
    "01_split": {"merge": 0, "split": 1},
    "02_split": {"merge": 0, "split": 2},
    "03_split": {"merge": 0, "split": 3},
    "01_merge": {"merge": 1, "split": 0},
    "02_merge": {"merge": 2, "split": 0},
    "01_mixed": {"merge": 1, "split": 1},
}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def parse_document(text):
    paragraphs = [
        p.strip()
        for p in re.split(r"\n\s*\n", text.strip())
        if p.strip()
    ]

    if len(paragraphs) < 2:
        raise ValueError("Expected heading and body paragraphs.")

    return paragraphs[0], paragraphs[1:]


def split_sentences(paragraph):
    sentences = [
        s.strip()
        for s in re.split(r"(?<=\u0964)\s*", paragraph)
        if s.strip()
    ]

    reconstructed = re.sub(r"\s+", "", "".join(sentences))
    original = re.sub(r"\s+", "", paragraph)

    if reconstructed != original:
        raise ValueError("Sentence segmentation changed content.")

    return sentences


def generate_condition(heading, body, merge_count, split_count, seed):
    rng = random.Random(seed)

    if not 0 <= merge_count <= len(body) - 1:
        raise ValueError("Invalid merge count.")

    # Select original paragraph boundaries for merging.
    merge_positions = sorted(
        rng.sample(range(len(body) - 1), merge_count)
    )

    # Select split points ONLY inside original paragraphs.
    # A newly merged paragraph boundary cannot become a split point.
    split_candidates = []

    for paragraph_index, paragraph in enumerate(body):
        sentences = split_sentences(paragraph)

        for sentence_index in range(len(sentences) - 1):
            split_candidates.append(
                (paragraph_index, sentence_index)
            )

    if not 0 <= split_count <= len(split_candidates):
        raise ValueError("Invalid split count.")

    selected_splits = set(
        rng.sample(split_candidates, split_count)
    )

    output_body = []
    current_chunk = []
    split_records = []

    for paragraph_index, paragraph in enumerate(body):
        sentences = split_sentences(paragraph)

        for sentence_index, sentence in enumerate(sentences):
            current_chunk.append(sentence)

            if (paragraph_index, sentence_index) in selected_splits:
                output_body.append(" ".join(current_chunk))
                current_chunk = []

                split_records.append({
                    "original_paragraph_index": paragraph_index + 1,
                    "after_sentence": sentence_index + 1,
                })

        # Preserve the original boundary unless this boundary is merged.
        if paragraph_index not in merge_positions:
            if current_chunk:
                output_body.append(" ".join(current_chunk))
                current_chunk = []

    if current_chunk:
        output_body.append(" ".join(current_chunk))

    output_text = "\n\n".join([heading] + output_body) + "\n"

    original_content = re.sub(r"\s+", "", heading + "".join(body))
    generated_content = re.sub(r"\s+", "", output_text)

    if original_content != generated_content:
        raise RuntimeError("Content integrity validation failed.")

    expected_paragraphs = len(body) - merge_count + split_count

    if len(output_body) != expected_paragraphs:
        raise RuntimeError(
            f"Paragraph count mismatch: expected {expected_paragraphs}, "
            f"got {len(output_body)}."
        )

    return output_text, {
        "merge_count": merge_count,
        "split_count": split_count,
        "merge_positions": merge_positions,
        "split_positions": split_records,
        "original_body_paragraphs": len(body),
        "generated_body_paragraphs": len(output_body),
        "content_integrity": "PASS",
    }


def main():
    parser = argparse.ArgumentParser(
        description="Generate Bengali structural-level synthetic noise."
    )
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()

    if not REFERENCE_PATH.is_file():
        raise FileNotFoundError(REFERENCE_PATH)

    source_bytes = REFERENCE_PATH.read_bytes()
    original = source_bytes.decode("utf-8-sig")
    heading, body = parse_document(original)

    total_split_points = sum(
        len(split_sentences(p)) - 1 for p in body
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    manifest = {
        "experiment": "Bengali structural-level synthetic noise",
        "document_id": "19704",
        "source_file": str(REFERENCE_PATH.relative_to(PROJECT_ROOT)),
        "source_file_sha256": sha256_bytes(source_bytes),
        "decoded_text_sha256": sha256_bytes(original.encode("utf-8")),
        "random_seed": args.seed,
        "heading_preserved": True,
        "original_body_paragraphs": len(body),
        "original_sentence_count": sum(
            len(split_sentences(p)) for p in body
        ),
        "eligible_merge_boundaries": len(body) - 1,
        "eligible_split_boundaries": total_split_points,
        "normalization": (
            "No Unicode normalization; whitespace ignored only "
            "during content-integrity validation."
        ),
        "conditions": {},
    }

    for label, settings in CONDITIONS.items():
        output_text, statistics = generate_condition(
            heading,
            body,
            settings["merge"],
            settings["split"],
            args.seed,
        )

        filename = f"19704_structural_{label}_seed{args.seed}.txt"
        output_path = OUTPUT_DIR / filename

        output_path.write_text(
            output_text,
            encoding="utf-8",
            newline="\n",
        )

        statistics["output_file"] = filename
        statistics["output_sha256"] = sha256_bytes(
            output_path.read_bytes()
        )

        manifest["conditions"][label] = statistics

        print(f"\nCondition: {label}")
        print("Merges:", statistics["merge_count"])
        print("Splits:", statistics["split_count"])
        print("Generated paragraphs:", statistics["generated_body_paragraphs"])
        print("Content integrity:", statistics["content_integrity"])
        print("Saved:", output_path)

    manifest_path = OUTPUT_DIR / "structural_noise_manifest.json"

    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=4),
        encoding="utf-8",
    )

    print("\n" + "=" * 55)
    print("STRUCTURAL NOISE GENERATION COMPLETED")
    print("Conditions:", len(CONDITIONS))
    print("Manifest:", manifest_path)


if __name__ == "__main__":
    main()
