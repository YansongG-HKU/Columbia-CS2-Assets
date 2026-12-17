#!/usr/bin/env python3
"""Verify a local CS2 delivery against pinned bytes; never extracts or writes."""
import argparse
import hashlib
import json
import stat
from pathlib import Path
from zipfile import BadZipFile, ZipFile


def verify(path, spec):
    # Hash and ZIP audit share the same handle so the result identifies what was read.
    with path.open("rb") as stream:
        if stream.read(128).startswith(b"version https://git-lfs.github.com/spec/v1"):
            raise ValueError(f"{path.name}: this is a Git LFS pointer, not the asset")
        stream.seek(0)
        digest = hashlib.sha256()
        size = 0
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            size += len(block)
            digest.update(block)
        actual = {"file": path.name, "bytes": size, "sha256": digest.hexdigest()}
        if spec is not None and any(actual[k] != spec[k] for k in actual):
            raise ValueError(f"{path.name}: bytes or SHA-256 do not match the pinned candidate")
        if path.suffix in (".zip", ".cok"):
            with ZipFile(stream) as archive:
                names = set()
                files = 0
                for entry in archive.infolist():
                    name = entry.orig_filename.rstrip("/")
                    parts = name.split("/")
                    if (not all(parts) or any(p in (".", "..") or p.rstrip(" .") != p for p in parts)
                            or any(ch in name for ch in (chr(92), ":", chr(0)))
                            or stat.S_ISLNK(entry.external_attr >> 16)):
                        raise ValueError(f"{path.name}: unsafe archive member {name!r}")
                    key = name.casefold()
                    if key in names:
                        raise ValueError(f"{path.name}: duplicate archive member {name!r}")
                    names.add(key)
                    files += not entry.is_dir()
                if not files or archive.testzip() is not None:
                    raise ValueError(f"{path.name}: empty archive or failed CRC")
        elif not size:
            raise ValueError(f"{path.name}: empty companion file")
        return actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="staged .zip or built ZIP-format .cok")
    parser.add_argument("--index", type=Path, help="candidate ZIP index (required for .zip)")
    args = parser.parse_args()
    path = args.file
    try:
        if path.suffix == ".zip" and args.index:
            rows = json.loads(args.index.read_text(encoding="utf-8"))
            matches = [row for row in rows if row["file"] == path.name]
            if len(matches) != 1:
                raise ValueError(f"{path.name}: require one unique index entry")
            result = [verify(path, matches[0])]
        elif path.suffix == ".cok" and args.index is None:
            result = [verify(path, None), verify(path.with_name(path.name + ".cid"), None)]
        else:
            parser.error("use .zip with --index or .cok without --index")
    except (OSError, ValueError, KeyError, TypeError, BadZipFile, RuntimeError, NotImplementedError) as err:
        parser.exit(1, f"Preflight failed: {err}\n")
    print(json.dumps({"stage": "offline_only", "editor_validated": False,
                      "artifacts": result}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
