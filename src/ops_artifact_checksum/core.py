"""SHA-256 / BLAKE2b checksum manifest generation and strict verification."""

from __future__ import annotations

import hashlib
from pathlib import Path

ALGORITHMS = {"sha256": hashlib.sha256, "blake2b": hashlib.blake2b}


def digest_file(path, algorithm="sha256"):
    if algorithm not in ALGORITHMS:
        raise ValueError(f"unsupported algorithm: {algorithm}")
    hasher = ALGORITHMS[algorithm]()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(64 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def build_manifest(paths, algorithm="sha256", root=None):
    lines = []
    base = Path(root) if root else None
    for raw in paths:
        path = Path(raw)
        targets = sorted(p for p in path.rglob("*") if p.is_file()) if path.is_dir() else [path]
        for target in targets:
            label = (
                str(target.relative_to(base))
                if base and target.is_relative_to(base)
                else str(target)
            )
            lines.append(f"{digest_file(target, algorithm)}  {label}")
    return "\n".join(lines) + ("\n" if lines else "")


def parse_manifest(text):
    entries = {}
    for line in str(text).splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        parts = stripped.split(None, 1)
        if len(parts) == 2:
            digest, name = parts
            entries[name.strip().lstrip("*")] = digest.strip()
    return entries


def verify_manifest(text, root=".", algorithm="sha256"):
    base = Path(root)
    results = []
    ok = True
    for name, expected in sorted(parse_manifest(text).items()):
        target = base / name
        if not target.exists():
            results.append({"path": name, "status": "missing", "expected": expected, "actual": ""})
            ok = False
            continue
        actual = digest_file(target, algorithm)
        status = "ok" if actual == expected else "mismatch"
        if status != "ok":
            ok = False
        results.append({"path": name, "status": status, "expected": expected, "actual": actual})
    return {"ok": ok, "results": results}
