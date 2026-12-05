"""Maintenance-only retained fixture bytes. No runner, trust or acceptance authority."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys

EXCLUDED = {".git", "__pycache__"}
KIND = "looppilot-retained-fixture-bytes"


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _regular_tree(path: Path) -> Path:
    path = path.absolute()
    for node in (path, *path.parents):
        if node.is_symlink() or node.is_junction():
            raise ValueError("capture path cannot traverse a link")
    return path.resolve()


def _name(value: object) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("capture requires relative file names")
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or ":" in value or "\\" in value or path.as_posix() != value:
        raise ValueError("capture file name is outside its boundary")
    if any(part in EXCLUDED for part in path.parts):
        raise ValueError("excluded metadata cannot be a retained artifact")
    return value


def _inventory(root: Path, *, source_exclusions: bool = True) -> dict[str, Path]:
    root = _regular_tree(root)
    if not root.is_dir():
        raise ValueError("capture directory is unavailable")
    stack = [root]
    files = {}
    while stack:
        directory = stack.pop()
        for path in sorted(directory.iterdir()):
            if path.name in EXCLUDED:
                if source_exclusions:
                    continue
                raise ValueError("unexpected excluded metadata in retained archive")
            _regular_tree(path)
            if path.is_dir():
                stack.append(path)
            elif path.is_file():
                name = _name(path.relative_to(root).as_posix())
                files[name] = path
            else:
                raise ValueError("capture contains a non-regular artifact")
    return dict(sorted(files.items()))


def _write(path: Path, raw: bytes) -> None:
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def export_snapshot(root: Path, output: Path, *, forbidden_bytes: tuple[bytes, ...] = ()) -> dict:
    """Retain the actual current files; incomplete output never gets a manifest."""
    root, output = _regular_tree(root), _regular_tree(output)
    if output.is_relative_to(root) or root.is_relative_to(output):
        raise ValueError("capture output must be disjoint from the source")
    if output.exists():
        raise ValueError("capture output already exists")
    files = _inventory(root)
    if not files:
        raise ValueError("capture requires actual files")
    output.mkdir(parents=True, exist_ok=False)
    retained = output / "files"
    retained.mkdir()
    pins = {}
    for name, path in files.items():
        raw = _regular_tree(path).read_bytes()
        if any(secret and secret in raw for secret in forbidden_bytes):
            raise ValueError("sensitive bytes detected; capture is not sealed")
        target = retained / name
        target.parent.mkdir(parents=True, exist_ok=True)
        _write(target, raw)
        pins[name] = {"sha256": _sha(raw), "bytes": len(raw)}
    current = _inventory(root)
    if current.keys() != files.keys() or any(_sha(path.read_bytes()) != pins[name]["sha256"] for name, path in current.items()):
        raise ValueError("source changed during capture; capture is not sealed")
    body = {"schema_version": 1, "kind": KIND, "source_root": str(root),
            "excluded_components": sorted(EXCLUDED), "files": pins}
    raw = (json.dumps(body, sort_keys=True, indent=2) + "\n").encode("utf-8")
    _write(output / "snapshot.json.partial", raw)
    os.replace(output / "snapshot.json.partial", output / "snapshot.json")
    receipt = {"classification": "retained bytes only; no producer certification or acceptance",
               "snapshot": str(output), "manifest_sha256": _sha(raw), "file_count": len(pins)}
    verify_snapshot(output, receipt["manifest_sha256"])
    return receipt


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate snapshot JSON key")
        result[key] = value
    return result


def verify_snapshot(output: Path, manifest_sha256: str) -> dict:
    """Read retained bytes only. The supplied pin is identity, never trust authority."""
    output = _regular_tree(output)
    if not re.fullmatch(r"[0-9a-f]{64}", manifest_sha256):
        raise ValueError("independently supplied raw manifest SHA-256 required")
    raw = _regular_tree(output / "snapshot.json").read_bytes()
    if _sha(raw) != manifest_sha256:
        raise ValueError("retained manifest changed")
    body = json.loads(raw, object_pairs_hook=_unique)
    if (set(body) != {"schema_version", "kind", "source_root", "excluded_components", "files"}
            or type(body["schema_version"]) is not int or body["schema_version"] != 1
            or body["kind"] != KIND or not isinstance(body["source_root"], str)
            or body["excluded_components"] != sorted(EXCLUDED)
            or not isinstance(body["files"], dict) or not body["files"]):
        raise ValueError("unsupported retained snapshot shape")
    files = _inventory(output / "files", source_exclusions=False)
    for name, pin in body["files"].items():
        _name(name)
        if (not isinstance(pin, dict) or set(pin) != {"sha256", "bytes"}
                or not isinstance(pin["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", pin["sha256"])
                or type(pin["bytes"]) is not int or pin["bytes"] < 0):
            raise ValueError("invalid retained file pin")
    if files.keys() != body["files"].keys():
        raise ValueError("retained inventory is incomplete or has extra files")
    for name, path in files.items():
        raw = path.read_bytes()
        if _sha(raw) != body["files"][name]["sha256"] or len(raw) != body["files"][name]["bytes"]:
            raise ValueError("retained file bytes changed")
    return {"classification": "verified retained byte identity only; not trust or acceptance",
            "snapshot": str(output), "manifest_sha256": manifest_sha256, "file_count": len(files)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    snapshot = commands.add_parser("snapshot")
    snapshot.add_argument("--root", type=Path, required=True)
    snapshot.add_argument("--output", type=Path, required=True)
    verify = commands.add_parser("verify")
    verify.add_argument("--snapshot", type=Path, required=True)
    verify.add_argument("--sha256", required=True)
    args = parser.parse_args(argv)
    try:
        result = export_snapshot(args.root, args.output) if args.command == "snapshot" else verify_snapshot(args.snapshot, args.sha256)
    except (OSError, ValueError, TypeError) as error:
        print("Capture failed: " + str(error), file=sys.stderr)
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
