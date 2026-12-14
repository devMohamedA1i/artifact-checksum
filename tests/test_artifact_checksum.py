import hashlib

from ops_artifact_checksum import build_manifest, digest_file, verify_manifest
from ops_artifact_checksum.cli import main


def test_roundtrip_sha256(tmp_path):
    target = tmp_path / "a.txt"
    target.write_bytes(b"hello")
    text = build_manifest([target], root=tmp_path)
    assert text.startswith(hashlib.sha256(b"hello").hexdigest())
    assert verify_manifest(text, root=tmp_path)["ok"] is True


def test_mismatch_and_missing(tmp_path):
    target = tmp_path / "a.txt"
    target.write_bytes(b"hello")
    text = build_manifest([target], root=tmp_path)
    target.write_bytes(b"changed")
    report = verify_manifest(text, root=tmp_path)
    assert report["ok"] is False
    assert report["results"][0]["status"] == "mismatch"
    assert verify_manifest(text, root=tmp_path / "elsewhere")["results"][0]["status"] == "missing"


def test_blake2b_and_cli(tmp_path, capsys):
    target = tmp_path / "b.bin"
    target.write_bytes(b"data")
    assert len(digest_file(target, "blake2b")) == 128
    manifest = tmp_path / "SHA256SUMS"
    assert main(["generate", str(target), "--root", str(tmp_path), "-o", str(manifest)]) == 0
    assert main(["verify", str(manifest), "--root", str(tmp_path)]) == 0
    assert "ok=True" in capsys.readouterr().out
