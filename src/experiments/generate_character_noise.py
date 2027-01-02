import argparse
import hashlib
import json
import random
import unicodedata
from collections import Counter
from pathlib import Path

import regex


PROJECT_ROOT = Path(__file__).resolve().parents[2]

REFERENCE_PATH = (
    PROJECT_ROOT / "data/ground_truth/19704_reference.txt"
)

OUTPUT_DIR = (
    PROJECT_ROOT / "results/controlled_noise/character_level"
)

SEED = 42

RATES = [0.00, 0.01, 0.03, 0.05, 0.10]

CONSONANTS = set(
    "কখগঘঙচছজঝঞটঠডঢণতথদধনপফবভমযরলশষসহড়ঢ়য়"
)

VOWEL_SIGNS = {
    "া": ["ি", "ী", "ে"],
    "ি": ["ী", "ু", "ে"],
    "ী": ["ি", "ু", "ে"],
    "ু": ["ূ", "ি", "ৃ"],
    "ূ": ["ু", "ী", "ৃ"],
    "ৃ": ["ু", "ূ"],
    "ে": ["ৈ", "ি", "ো"],
    "ৈ": ["ে", "ো"],
    "ো": ["ৌ", "ে"],
    "ৌ": ["ো", "ে"],
}

DIACRITICS = set("ঁংঃ়")

CONJUNCT_MARK = "্"

NOISE_OPERATIONS = [
    "consonant_substitution",
    "vowel_sign_substitution",
    "diacritic_deletion",
    "character_deletion",
    "conjunct_corruption",
]


def normalize_text(text):
    text = unicodedata.normalize("NFC", text)
    return " ".join(text.split())


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def available_operations(grapheme):
    operations = []

    if any(char in CONSONANTS for char in grapheme):
        operations.append("consonant_substitution")

    if any(char in VOWEL_SIGNS for char in grapheme):
        operations.append("vowel_sign_substitution")

    if any(char in DIACRITICS for char in grapheme):
        operations.append("diacritic_deletion")

    if len(grapheme) > 1:
        operations.append("character_deletion")

    if CONJUNCT_MARK in grapheme:
        operations.append("conjunct_corruption")

    return operations


def corrupt_grapheme(grapheme, operation, rng):
    chars = list(grapheme)

    if operation == "consonant_substitution":
        positions = [
            i for i, char in enumerate(chars)
            if char in CONSONANTS
        ]

        if not positions:
            return None

        position = rng.choice(positions)
        original = chars[position]

        alternatives = sorted(CONSONANTS - {original})
        chars[position] = rng.choice(alternatives)

    elif operation == "vowel_sign_substitution":
        positions = [
            i for i, char in enumerate(chars)
            if char in VOWEL_SIGNS
        ]

        if not positions:
            return None

        position = rng.choice(positions)
        original = chars[position]
        chars[position] = rng.choice(VOWEL_SIGNS[original])

    elif operation == "diacritic_deletion":
        positions = [
            i for i, char in enumerate(chars)
            if char in DIACRITICS
        ]

        if not positions:
            return None

        del chars[rng.choice(positions)]

    elif operation == "character_deletion":
        if len(chars) <= 1:
            return None

        del chars[rng.randrange(len(chars))]

    elif operation == "conjunct_corruption":
        positions = [
            i for i, char in enumerate(chars)
            if char == CONJUNCT_MARK
        ]

        if not positions:
            return None

        del chars[rng.choice(positions)]

    result = "".join(chars)

    if result == grapheme:
        return None

    return result


def generate_condition(text, rate, seed, eligible_indices):
    rng = random.Random(seed)

    graphemes = regex.findall(r"\X", text)

    target_count = round(len(eligible_indices) * rate)

    selected_indices = set(
        rng.sample(eligible_indices, target_count)
    )

    operation_counts = Counter()
    output_graphemes = []

    for index, grapheme in enumerate(graphemes):
        if index not in selected_indices:
            output_graphemes.append(grapheme)
            continue

        operations = available_operations(grapheme)
        operation = rng.choice(operations)

        corrupted = corrupt_grapheme(
            grapheme,
            operation,
            rng,
        )

        if corrupted is None:
            raise RuntimeError(
                f"Corruption failed at grapheme index {index}"
            )

        output_graphemes.append(corrupted)
        operation_counts[operation] += 1

    output_text = "".join(output_graphemes)

    return output_text, {
        "target_rate": rate,
        "eligible_graphemes": len(eligible_indices),
        "target_corrupted_graphemes": target_count,
        "actual_corrupted_graphemes": len(selected_indices),
        "actual_corruption_rate": (
            len(selected_indices) / len(eligible_indices)
            if eligible_indices else 0
        ),
        "operation_counts": dict(operation_counts),
        "seed": seed,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Generate reproducible Bengali character-level OCR noise."
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=SEED,
    )

    args = parser.parse_args()

    if not REFERENCE_PATH.is_file():
        raise FileNotFoundError(REFERENCE_PATH)

    original = REFERENCE_PATH.read_text(encoding="utf-8-sig")
    text = normalize_text(original)

    graphemes = regex.findall(r"\X", text)

    eligible_indices = [
        index
        for index, grapheme in enumerate(graphemes)
        if available_operations(grapheme)
    ]

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    manifest = {
        "experiment": "Bengali character-level synthetic noise",
        "source_file": str(REFERENCE_PATH.relative_to(PROJECT_ROOT)),
        "source_sha256": sha256_file(REFERENCE_PATH),
        "normalization": "NFC and collapsed whitespace",
        "random_seed": args.seed,
        "noise_operations": NOISE_OPERATIONS,
        "rate_definition": (
            "Proportion of eligible Bengali graphemes selected "
            "for one corruption operation."
        ),
        "total_graphemes": len(graphemes),
        "eligible_graphemes": len(eligible_indices),
        "conditions": {},
    }

    for rate in RATES:
        label = f"{int(rate * 100):02d}pct"

        output_text, statistics = generate_condition(
            text,
            rate,
            args.seed,
            eligible_indices,
        )

        filename = (
            f"19704_char_noise_{label}_seed{args.seed}.txt"
        )

        output_path = OUTPUT_DIR / filename

        output_path.write_text(
            output_text,
            encoding="utf-8",
        )

        statistics["output_file"] = filename
        statistics["output_sha256"] = sha256_file(output_path)

        manifest["conditions"][label] = statistics

        print(f"\nCondition: {label}")
        print(
            "Corrupted graphemes:",
            statistics["actual_corrupted_graphemes"],
        )
        print(
            "Actual rate:",
            f"{statistics['actual_corruption_rate'] * 100:.2f}%",
        )
        print("Operations:", statistics["operation_counts"])
        print("Saved:", output_path)

    manifest_path = OUTPUT_DIR / "character_noise_manifest.json"

    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=4),
        encoding="utf-8",
    )

    print("\n" + "=" * 55)
    print("CHARACTER NOISE GENERATION COMPLETED")
    print("Total graphemes:", len(graphemes))
    print("Eligible graphemes:", len(eligible_indices))
    print("Conditions generated:", len(RATES))
    print("Manifest:", manifest_path)


if __name__ == "__main__":
    main()
 