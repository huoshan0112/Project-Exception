"""Validate independent Unity readbacks. Never use scene motion as a flicker score."""
import argparse
import csv
from pathlib import Path
import math
import sys

SITES = ("fork", "bridge", "arcade", "shore", "counter")
FIELDS = ("view", "motion", "pairs", "samples", "mean_delta", "delta_gt12_pct", "delta_gt32_pct")


def read_capture(folder):
    log = (folder / "player.log").read_text(encoding="utf-8-sig")
    if ("LANDING_DONE glint sites=5" not in log or "1280x720 " not in log or
            any(token in log for token in ("Exception", "Shader error", "is not supported on this GPU"))):
        raise ValueError(f"Incomplete edge pass in {folder}")
    rows = {}
    with (folder / "glint.csv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        if tuple(next(reader)) != FIELDS:
            raise ValueError("Unexpected metrics format")
        for row in reader:
            if not row:
                continue
            view, motion, pairs, samples, mean, small, large = row
            key = (view, motion)
            if key in rows or int(pairs) != 20 or int(samples) != 20 * 1280 * 720:
                raise ValueError(f"Bad sample count or duplicate site {row}")
            mean, small, large = map(float, (mean, small, large))
            if not (math.isfinite(mean) and 0 <= mean <= 255 and 0 <= large <= small <= 100):
                raise ValueError(f"Invalid edge metrics {row}")
            rows[key] = row
    if set(rows) != {(site, m) for site in SITES for m in ("still", "pan")}:
        raise ValueError("Expected still and pan at five fixed cameras")
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    before, after = map(read_capture, (args.before, args.after))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("run",) + FIELDS)
    for name, rows in (("before", before), ("after", after)):
        for site in SITES:
            for mode in ("still", "pan"):
                writer.writerow([name] + rows[site, mode])
    for site in SITES:
        key = site, "still"
        if any(float(after[key][i]) > float(before[key][i]) for i in (5, 6)):
            print("Review static changes at", site, file=sys.stderr)


if __name__ == "__main__":
    main()
