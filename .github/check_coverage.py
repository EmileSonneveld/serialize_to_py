"""Fail CI if overall line coverage decreases, even below display precision."""

import json
import sys
from fractions import Fraction
from pathlib import Path


def coverage(filename):
    report = Path(filename)
    totals = json.loads(report.read_text())["totals"]
    covered = totals["covered_lines"]
    total = totals["num_statements"]
    if not total:
        sys.exit(f"::error::No executable lines in {report.name}")
    ratio = Fraction(covered, total)
    print(f"{report.name}: {covered}/{total} lines ({float(ratio):.2%})")
    return ratio


if __name__ == "__main__":
    base, current = map(coverage, sys.argv[1:])
    if current < base:
        print(
            f"::error::Line coverage dropped from {float(base):.6%} to {float(current):.6%}."
        )
        sys.exit(1)
