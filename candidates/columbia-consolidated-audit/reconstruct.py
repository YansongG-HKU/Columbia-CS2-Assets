"""Recover independent buildings directly from the hashed QA branch members."""
from hashlib import sha256
from pathlib import Path, PurePosixPath
import io
import json
import sys
import posixpath
import re
from zipfile import ZipFile

COMMIT = "1590175edd5d3a1910372100e853c3d76fa48332"
OVERLAY = "c5a057d192511fc9ac1b8c5ae31ce5f96ed25576b3a948f9fc5d6c13d734979e"


def digest(data):
    return sha256(data).hexdigest()


def members(root):
    for subtree in ["model-qa", "model-stage", "texture-optimization"]:
        for path in sorted((root / subtree).rglob("*")):
            if path.suffix.lower() in (".png", ".fbx", ".json"):
                yield path.read_bytes()
                continue
            if path.name.endswith((".zip.part01", ".zip.part001")):
                raw = b"".join(part.read_bytes() for part in
                               sorted(path.parent.glob(path.stem + ".part*")))
            elif path.suffix == ".zip":
                raw = path.read_bytes()
            else:
                continue
            with ZipFile(io.BytesIO(raw)) as z:
                for n in z.namelist():
                    if n.endswith((".png", ".fbx", ".json")):
                        yield z.read(n)


def recover(root, dest):
    overlay = root / "texture-optimization/20261224/consolidated/Columbia-pack-consolidated-overlay.zip"
    if digest(overlay.read_bytes()) != OVERLAY:
        raise ValueError(f"Expected {overlay} from {COMMIT}")
    with ZipFile(overlay) as z:
        manifest = json.loads(z.read("CANDIDATE-MEMBERS.json"))
    dest.mkdir(parents=True, exist_ok=False)
    buildings = {posixpath.dirname(n) for n in manifest if re.search(r"_\d+x\d+\.fbx$", n)}
    if len(buildings) != 19:
        raise ValueError("Missing source buildings")
    indexes = {}
    wanted = {n for n in manifest if posixpath.dirname(n) in buildings}
    # The only prop donor in the frozen building set is this emissive map.
    wanted.add("batch02/ColumbiaAlmaMaterScan/ColumbiaAlmaMaterScan_Emissive.png")
    manifest = {k: manifest[k] for k in sorted(wanted)}
    data_by_hash = {}
    for name, checksum in manifest.items():
        rel = PurePosixPath(name)
        if rel.is_absolute() or ".." in rel.parts or "\\" in name:
            raise ValueError(name)
        indexes.setdefault(checksum, []).append(name)
    for data in members(root):
        for name in indexes.pop(digest(data), []):
            data_by_hash[manifest[name]] = data
    for names in indexes.values():
        print("Unavailable:", *names)
    if indexes:
        raise ValueError("Incomplete, discard this output")
    def content(n):
        data = data_by_hash[manifest[n]]
        if digest(data) != manifest[n]:
            raise ValueError(n)
        return data

    for folder in sorted(buildings):
        out = dest / posixpath.basename(folder)
        out.mkdir()
        for name in manifest:
            if posixpath.dirname(name) == folder:
                (out / posixpath.basename(name)).write_bytes(content(name))
        path = out / "settings.json"
        conf = json.loads(path.read_bytes())
        shared = conf["sharedAssets"]
        donor_map = {}
        for alias, target in list(shared.items()):
            targetfile = posixpath.normpath(posixpath.join(folder, target))
            if posixpath.basename(alias) != alias or (out / alias).exists():
                raise ValueError(alias)
            if posixpath.dirname(targetfile) != folder:
                # Prefer the unqualified Main texture filename if LOD1 uses the same map.
                local = alias.replace("_LOD1_", "_")
                if shared.get(local) != target:
                    local = alias
                if local not in donor_map:
                    (out / local).write_bytes(content(targetfile))
                    donor_map[local] = targetfile
                if local == alias:
                    del shared[alias]
                else:
                    shared[alias] = local
        if donor_map:
            path.write_bytes((json.dumps(conf, indent=2) + "\n").encode("utf-8"))
        for alias, target in shared.items():
            if posixpath.basename(target) != target or not (out / target).is_file():
                raise ValueError((folder, alias, target))
        original = json.loads(content(folder + "/settings.json"))
        for alias, target in original["sharedAssets"].items():
            resolved = (out / shared.get(alias, alias)).read_bytes()
            if resolved != content(posixpath.normpath(posixpath.join(folder, target))):
                raise ValueError((folder, alias))
    print(f"Rebuilt {len(buildings)} independent buildings from {len(manifest)} SHA-checked members at {COMMIT}.")


if __name__ == "__main__":
    recover(Path(sys.argv[1]), Path(sys.argv[2]))
