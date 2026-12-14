"""CLI for ops-artifact-checksum."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import build_manifest, verify_manifest


def build_parser():
    p = argparse.ArgumentParser(
        prog="ops-artifact-checksum", description="Checksum manifests for artifacts."
    )
    sub = p.add_subparsers(dest="command", required=True)
    gen = sub.add_parser("generate", help="write a manifest for paths")
    gen.add_argument("paths", nargs="+", type=Path)
    gen.add_argument("--algorithm", choices=["sha256", "blake2b"], default="sha256")
    gen.add_argument("--output", "-o", type=Path)
    gen.add_argument("--root", type=Path, help="base directory for relative manifest paths")
    check = sub.add_parser("verify", help="verify a manifest against files on disk")
    check.add_argument("manifest", type=Path)
    check.add_argument("--algorithm", choices=["sha256", "blake2b"], default="sha256")
    check.add_argument("--root", type=Path, default=Path("."))
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "generate":
            text = build_manifest(args.paths, args.algorithm, root=args.root)
            if args.output:
                args.output.write_text(text, encoding="utf-8")
                print(f"wrote {text.count(chr(10))} entries to {args.output}")
            else:
                sys.stdout.write(text)
            return 0
        report = verify_manifest(
            args.manifest.read_text(encoding="utf-8"), args.root, args.algorithm
        )
        for entry in report["results"]:
            print(f"{entry['status']}: {entry['path']}")
        print(f"ok={report['ok']}")
        return 0 if report["ok"] else 1
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
