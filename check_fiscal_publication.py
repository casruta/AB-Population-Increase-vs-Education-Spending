"""Check that the README's committed fiscal outputs match the offline build."""

import argparse
import csv
from itertools import zip_longest
from pathlib import Path

from PIL import Image


CSV_PATH = Path("budget_data/education_per_resident.csv")
PNG_PATH = Path("plots/education_expense_per_resident.png")


def check_csv(published, rebuilt):
    """Compare CSV cells exactly at the precision written by the generator."""
    with published.open(encoding="utf-8", newline="") as left, rebuilt.open(
        encoding="utf-8", newline=""
    ) as right:
        for line, (actual, expected) in enumerate(
            zip_longest(csv.reader(left), csv.reader(right)), start=1
        ):
            if actual != expected:
                raise ValueError(f"{CSV_PATH}: published CSV differs on row {line}")


def check_png(published, rebuilt):
    """Compare decoded pixels, independent of PNG metadata and compression."""
    with Image.open(published) as left, Image.open(rebuilt) as right:
        if left.format != "PNG" or right.format != "PNG":
            raise ValueError(f"{PNG_PATH}: expected two PNG files")
        if left.size != right.size or left.convert("RGBA").tobytes() != right.convert("RGBA").tobytes():
            raise ValueError(f"{PNG_PATH}: published chart pixels differ from the rebuild")


def check_publication(published, rebuilt):
    for relative, compare in ((CSV_PATH, check_csv), (PNG_PATH, check_png)):
        published_file, rebuilt_file = published / relative, rebuilt / relative
        for file in (published_file, rebuilt_file):
            if not file.is_file():
                raise ValueError(f"Missing publication output: {file}")
        compare(published_file, rebuilt_file)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rebuild", type=Path, help="Directory produced by generate_all_charts.py")
    args = parser.parse_args()
    try:
        check_publication(Path(__file__).resolve().parent, args.rebuild)
    except (OSError, ValueError) as exc:
        parser.exit(
            status=1,
            message=f"Fiscal publication check failed: {exc}\n"
            "Check the reviewed source and rerun the offline build. "
            "Only update committed outputs if the difference is intended.\n",
        )
    print("Published fiscal CSV cells and spending chart pixels match the offline build.")


if __name__ == "__main__":
    main()
