"""CLI for cli-docker-bloat-scan."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import scan_image


def build_parser():
    p = argparse.ArgumentParser(
        prog="cli-docker-bloat-scan",
        description="Inspect image layers for oversized caches and slimming wins.",
    )
    p.add_argument("image")
    p.add_argument("--json", action="store_true")
    p.add_argument("--top", type=int, default=5)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        report = scan_image(args.image)
        if args.json:
            print(json.dumps(report.to_dict(), indent=2))
        else:
            print(
                f"image={report.image} total={report.total_bytes} bytes layers={len(report.layers)}"
            )
            for layer in report.largest[: args.top]:
                print(f"{layer.size:>12} {layer.created_by[:100]}")
            for rec in report.recommendations:
                print(f"recommendation: {rec}")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
