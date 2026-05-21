#!/usr/bin/env python3
from __future__ import annotations

import argparse
import functools
import sys
import time
from pathlib import Path
from typing import Callable


def timed(fn: Callable) -> Callable:
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = fn(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"[timing] {fn.__name__} took {elapsed:.3f}s", file=sys.stderr)
        return result

    return wrapper

non_empty = lambda line: bool(line.strip()) and not line.startswith(("#", "track", "browser"))

def count_lines(path: Path) -> int:
    with path.open("r") as fh:
        return sum(1 for line in fh if non_empty(line))

@timed
def count_unique_asisi_sites_hit(intersected_bed: Path) -> int:

    sites_hit: set[tuple[str, str, str]] = set()
    with intersected_bed.open("r") as fh:
        coords = [
            tuple(line.rstrip("\n").split("\t")[6:9])
            for line in fh
            if non_empty(line)
        ]
    sites_hit.update(coords)
    return len(sites_hit)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--sample", required=True, help="Sample id, e.g. Sample1")
    p.add_argument("--filtered", required=True, type=Path)
    p.add_argument("--intersected", required=True, type=Path)
    p.add_argument("--asisi-sites", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    return p.parse_args()


@timed
def main() -> None:
    args = parse_args()

    total_breaks = count_lines(args.filtered)
    asisi_breaks = count_lines(args.intersected)
    total_sites = count_lines(args.asisi_sites)
    sites_hit = count_unique_asisi_sites_hit(args.intersected)

    normalised = asisi_breaks / (total_breaks / 1000) if total_breaks else 0.0
    pct_sites_hit = (sites_hit / total_sites * 100) if total_sites else 0.0

    header = [
        "sample",
        "total_breaks",
        "asisi_breaks",
        "normalised_asisi_breaks",
        "asisi_sites_hit",
        "total_asisi_sites",
        "pct_sites_hit",
    ]
    row = [
        args.sample,
        total_breaks,
        asisi_breaks,
        f"{normalised:.6f}",
        sites_hit,
        total_sites,
        f"{pct_sites_hit:.4f}",
    ]

    with args.output.open("w") as fh:
        fh.write("\t".join(header) + "\n")
        fh.write("\t".join(str(v) for v in row) + "\n")

    print(
        f"[normalise] {args.sample}: asisi={asisi_breaks} "
        f"total={total_breaks} norm={normalised:.3f} "
        f"sites_hit={sites_hit}/{total_sites} ({pct_sites_hit:.1f}%)",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
