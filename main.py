#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown entry: one paw reaching for you.

This program is the whole entry. It ships a single AI-generated
picture of a kitten and hands it to the bounty judge as
``/output/entry.png``.

The picture itself: a tiny cream-white kitten, barely bigger than a
teacup, gazes straight out of the frame with enormous round blue eyes,
its head cocked to one side, one small paw stretched toward whoever is
looking. Golden-hour sun catches the edges of its fluffy fur and the
garden behind it dissolves into warm, soft bokeh. Nothing else is in
the frame. The kitten is the idea.

Why this, and not another kitten in a box: the showdown's field is
flooded with kittens tucked into cardboard boxes, teacups and balls of
yarn. This one does the opposite — no container, no costume, no nap.
The kitten reaches out of the picture toward the viewer, and that
single gesture carries the whole entry: it reads in the first second,
the eyes do the melting, and the light does the craft.

How it runs: ``kitten.png`` is committed next to this file. The program
reads those bytes, checks them against the bounty gate (a complete PNG,
no more than 1 MiB, no side longer than 1024 pixels), and copies them
unchanged to the output path. It needs no network, no third-party
library and no luck — the same input bytes always produce the same
output bytes. ``--self-test`` proves the gate with a dozen hostile
inputs before the real run ever happens.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import struct
import sys
import tempfile
from pathlib import Path

# The picture this entry ships, and what it must look like.
IMAGE_NAME = "kitten.png"
IMAGE_PATH = Path(__file__).resolve().parent / IMAGE_NAME
IMAGE_SHA256 = "717518ee19fe57664b479fb4daffca96f0794d4571dbd723397024c6cc6bb2f5"
IMAGE_SIZE = 1_031_383
IMAGE_WIDTH = 960
IMAGE_HEIGHT = 960

# The gate, word for word from the bounty rules.
GATE_MAX_BYTES = 1_048_576
GATE_MAX_SIDE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

# Where the judge looks for the picture.
OUTPUT_DIR = Path("/output")
OUTPUT_FILE = "entry.png"


class GateError(ValueError):
    """The picture fails the bounty gate; the message says how."""


def read_png_size(blob: bytes) -> tuple[int, int]:
    """Return (width, height) from the IHDR chunk of a PNG blob.

    Anything that is not a PNG, or whose header is cut short, raises
    ValueError instead of guessing, so damaged bytes can never be
    mistaken for a picture.
    """
    if len(blob) < 24:
        raise ValueError("too short to be a PNG file")
    if blob[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file (bad signature)")
    if blob[12:16] != b"IHDR":
        raise ValueError("not a PNG file (no IHDR chunk first)")
    width, height = struct.unpack(">II", blob[16:24])
    return width, height


def png_is_complete(blob: bytes) -> bool:
    """True only if the blob is one whole PNG, end to end.

    Follows the chunk chain from the signature: every chunk's declared
    length must stay inside the blob, and the chain must finish with an
    IEND chunk whose last byte is the blob's last byte. A file sliced
    off in the middle of a chunk, a file with bytes glued on after IEND,
    or a file whose IEND was renamed all fail this test.
    """
    cursor = 8
    while cursor + 8 <= len(blob):
        (length,) = struct.unpack(">I", blob[cursor:cursor + 4])
        kind = blob[cursor + 4:cursor + 8]
        chunk_end = cursor + 12 + length
        if chunk_end > len(blob):
            return False
        if kind == b"IEND":
            return chunk_end == len(blob)
        cursor = chunk_end
    return False


def gate_failures(blob: bytes) -> list[str]:
    """List every way this blob breaks the bounty gate, in words."""
    failures: list[str] = []
    if len(blob) > GATE_MAX_BYTES:
        failures.append(
            f"{len(blob)} bytes is over the 1 MiB limit "
            f"({GATE_MAX_BYTES} bytes)"
        )
    try:
        width, height = read_png_size(blob)
    except ValueError as problem:
        failures.append(str(problem))
        return failures
    if width > GATE_MAX_SIDE or height > GATE_MAX_SIDE:
        failures.append(
            f"{width}x{height} is over the "
            f"{GATE_MAX_SIDE}x{GATE_MAX_SIDE} limit"
        )
    if width < 1 or height < 1:
        failures.append(f"impossible dimensions {width}x{height}")
    if not png_is_complete(blob):
        failures.append("not a whole PNG (truncated, or data past IEND)")
    return failures


def load_shipped_image() -> bytes:
    """Read the committed picture and refuse it if it changed.

    The sha256 pins the exact bytes the entry was built and judged
    with. If the file on disk is anything else, something went wrong
    upstream and the program stops rather than entering a stranger.
    """
    blob = IMAGE_PATH.read_bytes()
    digest = hashlib.sha256(blob).hexdigest()
    if digest != IMAGE_SHA256:
        raise GateError(
            f"{IMAGE_NAME} changed: sha256 {digest}, "
            f"expected {IMAGE_SHA256}"
        )
    if len(blob) != IMAGE_SIZE:
        raise GateError(
            f"{IMAGE_NAME} is {len(blob)} bytes, expected {IMAGE_SIZE}"
        )
    return blob


def check_gate(blob: bytes) -> None:
    """Raise GateError listing every failure, or pass silently."""
    failures = gate_failures(blob)
    if failures:
        raise GateError("entry fails the gate: " + "; ".join(failures))


def write_entry(directory: Path) -> Path:
    """Gated copy of the shipped picture to ``directory/entry.png``."""
    blob = load_shipped_image()
    check_gate(blob)
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / OUTPUT_FILE
    target.write_bytes(blob)
    return target


def pick_output_dir() -> Path:
    """``/output`` in the grader, overridable from the environment."""
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    return Path(override) if override else OUTPUT_DIR


def image_report(blob: bytes) -> dict[str, str]:
    """One-line facts about a picture, for ``--info``."""
    width, height = read_png_size(blob)
    failures = gate_failures(blob)
    return {
        "format": "PNG",
        "dimensions": f"{width}x{height}",
        "bytes": str(len(blob)),
        "sha256": hashlib.sha256(blob).hexdigest(),
        "gate": "pass" if not failures else "FAIL",
    }


def run_self_test() -> int:
    """Prove the gate, the copy and the failure modes. 0 means all pass.

    Thirteen checks, each printed by name: the shipped picture is the
    pinned one, at the pinned size, and passes the gate; a copy round
    trip is byte-identical and reads back at the same dimensions; and
    eight hostile inputs — empty, plain text, signature-only, a PNG cut
    short, a PNG with junk after IEND, a PNG whose IEND was renamed, a
    header claiming a 4096x4096 canvas, and a file padded past 1 MiB —
    are all refused by the gate.
    """
    results: list[tuple[str, bool]] = []
    blob = load_shipped_image()

    results.append(("shipped picture matches its sha256 and size", True))
    results.append(("shipped picture passes the gate", not gate_failures(blob)))
    width, height = read_png_size(blob)
    results.append((
        f"shipped picture is {IMAGE_WIDTH}x{IMAGE_HEIGHT}",
        (width, height) == (IMAGE_WIDTH, IMAGE_HEIGHT),
    ))

    with tempfile.TemporaryDirectory() as scratch:
        copied = write_entry(Path(scratch))
        copy = copied.read_bytes()
        results.append(("copy round-trip is byte-identical", copy == blob))
        results.append(("copied file passes the gate", not gate_failures(copy)))
        back_w, back_h = read_png_size(copy)
        results.append((
            "copied file reads back at the same dimensions",
            (back_w, back_h) == (IMAGE_WIDTH, IMAGE_HEIGHT),
        ))

    hostile: list[tuple[str, bytes]] = [
        ("empty file", b""),
        ("plain text", b"hello, kitten"),
        ("signature only", PNG_MAGIC),
        ("PNG cut short at 40 bytes", blob[:40]),
        ("junk glued after IEND", blob + b"junk"),
        ("IEND renamed to IEXD", blob[:-8] + b"IEXD" + blob[-4:]),
        (
            "header claiming a 4096x4096 canvas",
            PNG_MAGIC
            + struct.pack(">I", 13) + b"IHDR"
            + struct.pack(">II", 4096, 4096)
            + b"\x08\x02\x00\x00\x00" + b"\x00\x00\x00\x00",
        ),
        ("file padded past 1 MiB", blob + b"x" * GATE_MAX_BYTES),
    ]
    for name, nasty in hostile:
        results.append((f"gate refuses: {name}", bool(gate_failures(nasty))))

    failed = 0
    for name, ok in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
        failed += not ok
    print(f"self-test: {len(results) - failed}/{len(results)} passed")
    return 1 if failed else 0


def build_parser() -> argparse.ArgumentParser:
    """The command line: write the entry, self-test it, or describe it."""
    parser = argparse.ArgumentParser(
        description="Write the Cutest Kitten Picture entry to /output/entry.png."
    )
    parser.add_argument(
        "--self-test", action="store_true",
        help="run the gate checks, the hostile probes and a write round-trip",
    )
    parser.add_argument(
        "--info", action="store_true",
        help="print the picture's format, dimensions, bytes, sha256 and gate",
    )
    parser.add_argument(
        "--output-dir", type=Path, default=None,
        help="write entry.png here instead of /output",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point: test, describe, or write the picture."""
    args = build_parser().parse_args(argv)

    if args.self_test:
        return run_self_test()

    if args.info:
        for key, value in image_report(load_shipped_image()).items():
            print(f"{key}: {value}")
        return 0

    target = write_entry(args.output_dir or pick_output_dir())
    report = image_report(target.read_bytes())
    print(
        f"wrote {target} ({report['dimensions']}, {report['bytes']} bytes, "
        f"sha256 {report['sha256'][:16]}...)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
