"""Replay verified Zstandard deltas in a fresh directory. Source QA tree is never edited."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
from hashlib import sha256
from pathlib import Path
import json
import zipfile

import zstandard as zstd

from reconstruct import recover

HERE = Path(__file__).parent
EVIDENCE = HERE / "evidence"
BASE = "NA_ColumbiaLowLibrary_13x10"
DOME = BASE + "_LOD2.fbx"


def read(name):
    return json.loads((EVIDENCE / name).read_bytes())


def digest(data):
    return sha256(data).hexdigest()


def update(path, oldsha, expected, archive, encode_from):
    old = path.read_bytes()
    if digest(old) != oldsha:
        raise ValueError(("Unexpected FBX source", path))
    dictionary = zstd.ZstdCompressionDict(old, dict_type=zstd.DICT_TYPE_RAWCONTENT)
    if encode_from is not None:
        new = encode_from.read_bytes()
        if digest(new) != expected:
            raise ValueError(("Wrong candidate", path))
        patch = zstd.ZstdCompressor(dict_data=dictionary, level=10).compress(new)
        archive[path.name] = b64encode(patch).decode("ascii")
    else:
        patch = b64decode(archive[path.name], validate=True)
        new = zstd.ZstdDecompressor(dict_data=dictionary).decompress(patch)
        if digest(new) != expected:
            raise ValueError(("Unexpected target bytes", path))
        path.write_bytes(new)


def apply(tree, bundle, with_dome, candidate=None, crown=None):
    changes = read("changes.json")
    low = read("crown.json")
    buildings = read("evidence.json")["buildings"]
    archive = json.loads(bundle.read_bytes()) if candidate is None else {}
    for base, info in buildings.items():
        folder = tree / info["folder"]
        for name, original in info["files"].items():
            expected = original["sha256"]
            path = folder / name
            if name in changes:
                update(path, changes[name]["source_sha256"], expected, archive,
                       (candidate / info["folder"] / name) if candidate else None)
            if name == DOME and with_dome:
                update(path, expected, low["candidate_sha256"], archive,
                       (crown / name) if crown else None)
                expected = low["candidate_sha256"]
            if candidate is None and digest(path.read_bytes()) != expected:
                raise ValueError(("Mismatch", path))
        if {p.name for p in folder.iterdir()} != set(info["files"]):
            raise ValueError(("Unexpected members", folder))
    if candidate is not None:
        with bundle.open("x", encoding="utf-8") as f:
            json.dump(archive, f, indent=2, sort_keys=True)
            f.write("\n")


def pack(tree, dest):
    dest.mkdir(parents=True, exist_ok=False)
    for folder in sorted(tree.iterdir()):
        files = sorted(folder.iterdir())
        path = dest / (folder.name + ".zip")
        with zipfile.ZipFile(path, "x") as archive:
            for f in files:
                name = f.relative_to(tree).as_posix()
                archive.writestr(zipfile.ZipInfo(name), f.read_bytes(), zipfile.ZIP_DEFLATED, 6)
        with zipfile.ZipFile(path) as archive:
            for f in files:
                if archive.read(f.relative_to(tree).as_posix()) != f.read_bytes():
                    raise ValueError(path)
        print(folder.name, sum(f.stat().st_size for f in files), path.stat().st_size,
              digest(path.read_bytes()))


def main():
    parser = ArgumentParser()
    parser.add_argument("qa", type=Path, help="1590175 QA worktree with required LFS textures")
    parser.add_argument("output", type=Path, help="new directory")
    parser.add_argument("--with-low-crown", action="store_true")
    parser.add_argument("--archives", type=Path, help="optional new directory of per-building ZIPs")
    args = parser.parse_args()
    for dst in (args.output, args.archives):
        if dst and (dst.exists() or dst.resolve().is_relative_to(args.qa.resolve())):
            raise ValueError("Use new directories outside the input tree")
    if args.archives and (args.archives.resolve().is_relative_to(args.output.resolve())
                          or args.output.resolve().is_relative_to(args.archives.resolve())):
        raise ValueError("Archive and model directories must be separate")
    recover(args.qa, args.output)
    apply(args.output, HERE / "standalone-deltas.json", args.with_low_crown)
    if args.archives:
        pack(args.output, args.archives)
    print("All 19 building directories matched the expected SHA-256 inventory.")


if __name__ == "__main__":
    main()
