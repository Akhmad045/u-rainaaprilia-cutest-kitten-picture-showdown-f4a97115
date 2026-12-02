#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown: a tiny paw reaches for you.

An entry for the make.fun bounty of the same name. The program carries
one AI-generated picture — a tiny cream-white kitten with huge round blue
eyes looking straight into the camera, head tilted, one small paw
reaching toward the viewer, its fluffy fur rimmed in warm golden-hour
light — and writes it to /output/entry.png for the pairwise kitten
picture judge.

Why this picture: the field is full of kittens in cardboard boxes,
teacups and yarn balls, so this entry takes a fresh angle instead. No
prop, no costume, no sleeping pose — the kitten itself does the work.
It looks you in the eye and reaches out a paw, as if asking to be
picked up: the cuteness lands in the first second, the eyes do the
melting, and the golden rim light gives the frame its craft. One clear
moment, nothing else competing for the judge's eye.

The image is committed in this repository as kitten.png (960x960, PNG)
and main.py only copies it, byte for byte, to the output path. There is
no network access, no image library and no randomness: the same bytes
come out on every run, plain or optimised. Before writing, the program
runs the bounty gate — a whole PNG, at most 1 MiB and 1024 by 1024
pixels — and refuses to write a file that fails it.
"""

from __future__ import annotations

import argparse
import hashlib
import struct
import sys
import tempfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "kitten.png"
DEFAULT_OUTPUT_DIR = Path("/output")
OUTPUT_NAME = "entry.png"

# The committed picture, as generated and resized for the gate.
EXPECTED_SHA256 = "717518ee19fe57664b479fb4daffca96f0794d4571dbd723397024c6cc6bb2f5"
EXPECTED_BYTES = 1031383
EXPECTED_WIDTH = 960
EXPECTED_HEIGHT = 960

# The bounty gate from RULES.txt.
MAX_BYTES = 1_048_576
MAX_SIDE = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a PNG's IHDR chunk.

    Raises ValueError when the bytes are not a PNG or the header is
    truncated, so a corrupt file can never pass as a picture.
    """
    if len(data) < 24 or data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file (bad signature)")
    if data[12:16] != b"IHDR":
        raise ValueError("not a PNG file (missing IHDR chunk)")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def is_whole_png(data: bytes) -> bool:
    """True only when the bytes are a complete PNG, ending in IEND.

    Walks the chunk chain from the IHDR onward: each chunk must fit
    inside the file, and the chain must end with an IEND chunk that
    lands exactly on the last byte. A file cut short mid-chunk, or
    with trailing garbage after IEND, is not a whole PNG.
    """
    pos = 8
    saw_iend = False
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        chunk_type = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(data):
            return False
        if chunk_type == b"IEND":
            saw_iend = True
            return end == len(data)
        pos = end
    return saw_iend


def gate_problems(data: bytes) -> list[str]:
    """Every way `data` can fail the bounty gate, as plain sentences."""
    problems: list[str] = []
    if len(data) > MAX_BYTES:
        problems.append(
            f"file is {len(data)} bytes, over the 1 MiB limit ({MAX_BYTES})"
        )
    try:
        width, height = png_dimensions(data)
    except ValueError as exc:
        problems.append(str(exc))
        return problems
    if width > MAX_SIDE or height > MAX_SIDE:
        problems.append(
            f"image is {width}x{height}, over the {MAX_SIDE}x{MAX_SIDE} limit"
        )
    if width <= 0 or height <= 0:
        problems.append(f"image has an impossible size of {width}x{height}")
    if not is_whole_png(data):
        problems.append("file is not a whole PNG (truncated or trailing data)")
    return problems


def check_entry(data: bytes) -> None:
    """Raise ValueError with every gate failure, or return silently."""
    problems = gate_problems(data)
    if problems:
        raise ValueError("entry fails the gate: " + "; ".join(problems))


def write_entry(output_dir: Path) -> Path:
    """Copy the committed picture to <output_dir>/entry.png, gated."""
    data = SOURCE.read_bytes()
    if hashlib.sha256(data).hexdigest() != EXPECTED_SHA256:
        raise ValueError(
            "kitten.png does not match the committed picture "
            f"(expected sha256 {EXPECTED_SHA256})"
        )
    check_entry(data)
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / OUTPUT_NAME
    destination.write_bytes(data)
    return destination


def output_dir_from_env() -> Path:
    """$MAKEFUN_OUTPUT_DIR outside the grader, /output inside it."""
    import os

    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    return Path(override) if override else DEFAULT_OUTPUT_DIR


def describe(data: bytes) -> dict[str, str]:
    """Format, dimensions, size and hash of one picture, for --info."""
    width, height = png_dimensions(data)
    return {
        "format": "PNG",
        "dimensions": f"{width}x{height}",
        "bytes": str(len(data)),
        "sha256": hashlib.sha256(data).hexdigest(),
        "gate": "pass" if not gate_problems(data) else "FAIL",
    }


def self_test() -> int:
    """Gate checks, bad-input probes and a write round-trip.

    Returns 0 when every check passes, 1 otherwise, printing one line
    per check so a failure names exactly what went wrong.
    """
    checks: list[tuple[str, bool]] = []
    data = SOURCE.read_bytes()

    checks.append(("source is the committed picture", (
        hashlib.sha256(data).hexdigest() == EXPECTED_SHA256
        and len(data) == EXPECTED_BYTES
    )))
    checks.append(("source passes the gate", not gate_problems(data)))
    width, height = png_dimensions(data)
    checks.append(("source is 960x960", (width, height) == (EXPECTED_WIDTH, EXPECTED_HEIGHT)))

    with tempfile.TemporaryDirectory() as tmp:
        out = write_entry(Path(tmp))
        written = out.read_bytes()
        checks.append(("round-trip is byte-identical", written == data))
        checks.append(("written file passes the gate", not gate_problems(written)))

    # Bad inputs the gate must refuse: empty, plain text, truncated PNG,
    # a PNG header claiming an oversized canvas, and an oversized file.
    checks.append(("empty file rejected", bool(gate_problems(b""))))
    checks.append(("text file rejected", bool(gate_problems(b"hello, kitten"))))
    checks.append(("truncated PNG rejected", bool(gate_problems(data[:40]))))
    checks.append(("trailing garbage rejected", bool(gate_problems(data + b"junk"))))
    huge_header = (
        PNG_SIGNATURE
        + struct.pack(">I", 13) + b"IHDR"
        + struct.pack(">II", 4096, 4096)
        + b"\x08\x02\x00\x00\x00" + b"\x00\x00\x00\x00"
    )
    checks.append(("oversized canvas rejected", bool(gate_problems(huge_header))))
    checks.append(("signature-only file rejected", bool(gate_problems(PNG_SIGNATURE))))
    checks.append(("IEND renamed to IEXD rejected", bool(gate_problems(
        data[:-8] + b"IEXD" + data[-4:]
    ))))
    with tempfile.TemporaryDirectory() as tmp:
        out = write_entry(Path(tmp))
        w, h = png_dimensions(out.read_bytes())
        checks.append(("written file reads back 960x960", (w, h) == (960, 960)))

    failed = 0
    for name, passed in checks:
        print(f"{'PASS' if passed else 'FAIL'}  {name}")
        failed += not passed
    print(f"self-test: {len(checks) - failed}/{len(checks)} passed")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    """Write the entry, or run --self-test / --info instead."""
    parser = argparse.ArgumentParser(
        description="Write the Cutest Kitten Picture entry to /output/entry.png."
    )
    parser.add_argument("--self-test", action="store_true",
                        help="run the gate checks and a write round-trip")
    parser.add_argument("--info", action="store_true",
                        help="print the picture's format, size and sha256")
    parser.add_argument("--output-dir", type=Path, default=None,
                        help="write entry.png here instead of /output")
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()

    if args.info:
        for key, value in describe(SOURCE.read_bytes()).items():
            print(f"{key}: {value}")
        return 0

    destination = write_entry(args.output_dir or output_dir_from_env())
    info = describe(destination.read_bytes())
    print(f"wrote {destination} ({info['dimensions']}, "
          f"{info['bytes']} bytes, sha256 {info['sha256'][:16]}...)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
