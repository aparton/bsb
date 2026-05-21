#!/usr/bin/env python3
from __future__ import annotations

import argparse
import functools
import sys
import time
from pathlib import Path
from typing import Callable, Iterable, Iterator

def timed(fn: Callable) -> Callable:

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = fn(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"[timing] {fn.__name__} took {elapsed:.3f}s", file=sys.stderr)
        return result

    return wrapper


def filter_lines(
    lines: Iterable[str], predicate: Callable[[list[str]], bool]
) -> Iterator[str]:
    for line in lines:
        stripped = line.rstrip("\n")
        if not stripped or stripped.startswith(("#", "track", "browser")):
            continue
        fields = stripped.split("\t")
        if predicate(fields):
            yield stripped + "\n"


@timed
def run(input_path: Path, output_path: Path, min_mapq: int) -> tuple[int, int]:
    keep = lambda fields: len(fields) >= 5 and int(fields[4]) >= min_mapq

    kept = total = 0
    with input_path.open("r") as fin, output_path.open("w") as fout:
        def counting(it: Iterable[str]) -> Iterator[str]:
            nonlocal total
            for ln in it:
                total += 1
                yield ln

        for surviving in filter_lines(counting(fin), keep):
            fout.write(surviving)
            kept += 1

    return kept, total


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--input", "-i", required=True, type=Path, help="Input BED")
    p.add_argument("--output", "-o", required=True, type=Path, help="Output BED")
    p.add_argument(
        "--min-mapq",
        type=int,
        default=30,
        help="Minimum mapQ to keep (default: 30)",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()
    kept, total = run(args.input, args.output, args.min_mapq)
    pct = (kept / total * 100) if total else 0.0
    print(
        f"[filter_bed] {args.input.name}: kept {kept}/{total} "
        f"({pct:.1f}%) at mapQ >= {args.min_mapq}",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
