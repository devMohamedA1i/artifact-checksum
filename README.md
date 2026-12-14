# ops-artifact-checksum

Generates and verifies SHA-256/BLAKE2b `SHA256SUMS` manifests with strict drift checks.
Written in Python for DevOps, observability, and release operations, it runs locally and its test suite is fully testable offline.

## Problem

Release artifacts need tamper-evident inventories. This tool writes coreutils-style manifests and fails verification on the first missing or changed file.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Generate a manifest:

```bash
ops-artifact-checksum generate dist/ --root . --output SHA256SUMS
```

3. Verify in CI:

```bash
ops-artifact-checksum verify SHA256SUMS --root .
```

## Architecture

Files are hashed in 64 KiB chunks with SHA-256 or BLAKE2b. Manifests use the two-space `<digest>  <path>` format; verification reports `ok`, `mismatch`, or `missing` per entry and exits `1` on any failure.

## Usage

```python
from ops_artifact_checksum import build_manifest, verify_manifest

text = build_manifest(["dist/app.tar.gz"], root=".")
print(verify_manifest(text, root=".")["ok"])
```

CLI commands: `generate PATHS... [--algorithm sha256|blake2b] [--root DIR] [--output FILE]` and `verify MANIFEST [--algorithm ...] [--root DIR]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
