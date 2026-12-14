"""Command line entry point for local preflight."""
import argparse
import json
from pathlib import Path
import re
import sys

from . import __version__
from .images import batch, FORMATS
from .review import vi, commerce


def path_arg(value):
    # Path("") silently becomes the current directory, e.g. for an unset shell variable.
    if not value.strip():
        raise argparse.ArgumentTypeError("empty path; use '.' for the current directory")
    return Path(value)


def dimensions(value):
    if not re.fullmatch(r"[1-9][0-9]{0,5}x[1-9][0-9]{0,5}", value):
        raise argparse.ArgumentTypeError("use WIDTHxHEIGHT, e.g. 800x800")
    return tuple(map(int, value.split("x")))


def color(value):
    if not re.fullmatch("#[0-9A-Fa-f]{6}", value):
        raise argparse.ArgumentTypeError("use '#RRGGBB'")
    return value


def main():
    parser = argparse.ArgumentParser(prog="python -m designflow", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    images = commands.add_parser("images", help="inspect or export still images")
    images.add_argument("source", type=path_arg)
    images.add_argument("--expect", type=dimensions, help="check input WIDTHxHEIGHT")
    images.add_argument("--out", type=path_arg, help="separate directory; existing files are protected")
    images.add_argument("--format", choices=FORMATS, dest="fmt")
    images.add_argument("--fit", type=dimensions, help="shrink within WIDTHxHEIGHT")
    images.add_argument("--background", type=color, help="matte for transparent JPEG exports")
    for name, help_text in [("vi", "check a usage manifest"), ("commerce", "check an image slot")]:
        check = commands.add_parser(name, help=help_text)
        check.add_argument("standard", type=path_arg)
        check.add_argument("sample", type=path_arg)
    deck = commands.add_parser("ppt", help="check PPTX text runs and text density")
    deck.add_argument("file", type=path_arg)
    deck.add_argument("--min-pt", type=float, required=True)
    deck.add_argument("--max-chars", type=int, required=True)
    args = parser.parse_args()
    try:
        if args.command == "images":
            if not args.out and (args.fit or args.fmt or args.background):
                images.error("export options require --out")
            rows = batch(args.source, expect=args.expect, out=args.out, fmt=args.fmt,
                         fit=args.fit, background=args.background)
        elif args.command == "ppt":
            from .deck import review_deck
            rows = review_deck(args.file, args.min_pt, args.max_chars)
        else:
            check = vi if args.command == "vi" else commerce
            rows = check(args.standard, args.sample)
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(rows, indent=2, ensure_ascii=False))
    if any(row.get("error") for row in rows):
        return 2
    return int(any(row.get("issues") or row.get("unknown_size_runs") for row in rows))


if __name__ == "__main__":
    sys.exit(main())
