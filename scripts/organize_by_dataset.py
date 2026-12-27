"""
Pool train/ and test/, then split 85/15 by class into
dataset/{train,test}/<age_class>/.

Assumes UTKFace-style names that start with the age,
e.g. 17_0_2_2017.jpg.

Originals are not modified. Run from the folder that contains train/ and test/.
"""

# cd UTKFace
# python ../scripts/organize_by_dataset.py

import random
import shutil
from collections import Counter
from pathlib import Path

OUT = Path("dataset")
CLASSES = [
    ("00_12", 0, 12),
    ("13_14", 13, 14),
    ("15_17", 15, 17),
    ("18_20", 18, 20),
    ("21_plus", 21, 120)
]

TEST_FRACTION = 0.15
EXTENSIONS = {".jpg", ".jpeg", ".png"}


def age_class(path):
    prefix = path.name.split("_")[0]
    if not prefix.isdigit():
        return None

    age = int(prefix)
    return next(
        (name for name, lo, hi in CLASSES if lo <= age <= hi),
        None
    )


def copy(files, split, label):
    target = OUT / split / label
    target.mkdir(parents=True, exist_ok=True)

    for f in files:
        # Keep the parent folder in the name to avoid overwriting duplicates
        shutil.copy2(
            f,
            target / f"{f.stem}__{f.parent.name}{f.suffix}"
        )


def main():
    if OUT.exists():
        raise SystemExit(
            "dataset/ already exists. Rename or remove it first."
        )

    for source in ("train", "test"):
        if not Path(source).is_dir():
            raise SystemExit(f"Folder '{source}' not found.")

    random.seed(42)

    counts = Counter()
    skipped = []

    groups = {name: [] for name, _, _ in CLASSES}
    seen = set()

    # Pool images from original train and test folders
    for source in ("train", "test"):
        for f in sorted(Path(source).rglob("*")):
            if f.suffix.lower() not in EXTENSIONS or f.name in seen:
                continue

            seen.add(f.name)

            label = age_class(f)

            if label:
                groups[label].append(f)
            else:
                skipped.append(f)

    # Split each age class into 85% train and 15% test
    for label, files in groups.items():
        random.shuffle(files)

        n_test = round(len(files) * TEST_FRACTION)

        splits = {
            "test": files[:n_test],
            "train": files[n_test:]
        }

        for split, chosen in splits.items():
            copy(chosen, split, label)
            counts[split, label] += len(chosen)

    # Print final dataset statistics
    for (split, label), n in sorted(counts.items()):
        print(f"{split:5} {label:8} {n}")

    print(f"Skipped (no readable age): {len(skipped)}")

    for f in skipped[:10]:
        print("  ", f)


if __name__ == "__main__":
    main()