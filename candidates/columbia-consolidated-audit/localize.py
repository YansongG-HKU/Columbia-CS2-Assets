"""Re-encode only non-local PNG references, preserving every other parsed FBX field."""
from pathlib import Path
import array
import hashlib
import json
import shutil
import struct
import sys
from io_scene_fbx import parse_fbx, encode_bin

# Same typed FBX tree fingerprint and encoder as tools/prepare_portable_assets.py.
METHODS = {
    ord("B"): "add_bool", ord("C"): "add_char", ord("Z"): "add_int8",
    ord("Y"): "add_int16", ord("I"): "add_int32", ord("L"): "add_int64",
    ord("F"): "add_float32", ord("D"): "add_float64", ord("R"): "add_bytes",
    ord("S"): "add_string", ord("i"): "add_int32_array",
    ord("l"): "add_int64_array", ord("f"): "add_float32_array",
    ord("d"): "add_float64_array", ord("b"): "add_bool_array",
    ord("c"): "add_byte_array",
}


def normalized_digest(root):
    """Hash all decoded nodes and typed properties, including version."""
    digest = hashlib.sha256()
    def visit(elem):
        digest.update(struct.pack("<I", len(elem.id)) + elem.id)
        digest.update(struct.pack("<I", len(elem.props)))
        for kind, value in zip(elem.props_type, elem.props):
            digest.update(bytes([kind]))
            if isinstance(value, array.array):
                blob = value.typecode.encode() + value.tobytes()
            elif isinstance(value, bytes):
                blob = value
            else:
                blob = repr(value).encode()
            digest.update(struct.pack("<Q", len(blob)) + blob)
        digest.update(struct.pack("<I", len(elem.elems)))
        for child in elem.elems:
            visit(child)
    visit(root)
    return digest.hexdigest()



def clone(node):
    out = encode_bin.FBXElem(node.id)
    for kind, value in zip(node.props_type, node.props):
        getattr(out, METHODS[kind])(value)
    out.elems = [clone(c) for c in node.elems]
    return out


def localize(src, dst, report):
    if dst.exists() or dst.resolve().is_relative_to(src.resolve()):
        raise ValueError("Use a new sibling directory.")
    shutil.copytree(src, dst)
    result = {}
    for path in sorted(dst.glob("*/*.fbx")):
        root, version = parse_fbx.parse(str(path))
        before = hashlib.sha256(path.read_bytes()).hexdigest()
        replacements = []
        aliases = json.loads((path.parent / "settings.json").read_bytes())["sharedAssets"]

        def visit(node):
            for idx, value in enumerate(node.props):
                if not isinstance(value, bytes) or not value.lower().endswith(b'.png'):
                    continue
                name = value.replace(bytes([92]), b'/').split(b'/')[-1]
                name = aliases.get(name.decode(), name.decode()).encode()
                if not (path.parent / name.decode()).is_file():
                    raise ValueError((path, value))
                if name != value:
                    if node.id.lower() not in (b'filename', b'relativefilename', b'p'):
                        raise ValueError((path, node.id, value))
                    replacements.append((node.id.decode(), b'../' in value))
                    node.props[idx] = name
            for child in node.elems:
                visit(child)

        visit(root)
        if replacements:
            expected = normalized_digest(root)
            with encode_bin.FBXElem.enable_multithreading_cm():
                output = clone(root)
            encode_bin.write(str(path), output, version)
            check, check_version = parse_fbx.parse(str(path))
            if check_version != version or normalized_digest(check) != expected:
                raise ValueError(path)
            result[path.name] = {
                "source_sha256": before, "normalized_tree_sha256": expected,
                "localized_png_fields": len(replacements),
                "parent_traversal_fields": sum(parent for k, parent in replacements)
            }
    report.write_text(json.dumps(result, indent=2) + "\n")
    print("Files with localized PNG paths:", len(result))


if __name__ == "__main__":
    localize(*[Path(s) for s in sys.argv[sys.argv.index('--') + 1:]])
