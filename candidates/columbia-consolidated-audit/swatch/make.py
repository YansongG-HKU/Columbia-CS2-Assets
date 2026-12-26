"""Optional swatch experiment. Only change UV and UVIndex on verified faces."""
from pathlib import Path
from hashlib import sha256
import array
import json
import shutil
import sys

import numpy as np
from io_scene_fbx import parse_fbx, encode_bin

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from blender_audit import inspect
from low_crown import node
from localize import clone, normalized_digest


def derive(path, ids):
    root, version = parse_fbx.parse(str(path))
    g = node(root, 'Objects', 'Geometry')

    def field(key, n):
        return np.array(node(g, *key.split('/')).props[0]).reshape(-1, n)

    indices = field('PolygonVertexIndex', 3)[ids]
    indices[:, 2] = ~indices[:, 2]
    v = field('Vertices', 3)[indices]
    pool = field('LayerElementUV/UV', 2)
    ui = field('LayerElementUV/UVIndex', 3)
    uv = pool[ui[ids]]
    assert (np.ptp(uv, axis=1) == 0).all()
    n = field('LayerElementNormal/Normals', 3)[field('LayerElementNormal/NormalsIndex',3)[ids]]
    t = field('LayerElementTangent/Tangents', 3).reshape(-1,3,3)[ids]
    b = field('LayerElementBinormal/Binormals', 3).reshape(-1,3,3)[ids]
    frames = np.stack([t, b, n], axis=-1)
    gram = frames.transpose(0,1,3,2) @ frames
    valid = (abs(gram - np.eye(3)) < 1e-5).all(axis=(1,2,3))
    valid &= (np.ptp(frames, axis=1) < 1e-5).all(axis=(1,2))
    if not valid.any():
        return valid, None
    coords = v[valid] @ frames[valid, 0]
    assert (np.ptp(coords[:, :, 2], axis=1) < 1e-5).all()
    xy = coords[:, :, :2]
    xy = xy - xy.mean(axis=1, keepdims=True)
    # Maximum two texels per axis. Same mirrored tangent orientation as the source.
    adjusted = uv[valid] + xy * (2/4096) / abs(xy).max(axis=(1,2), keepdims=True)
    half = adjusted.astype(np.float16).astype(float)
    signs = np.sign(np.linalg.det(frames[valid,0]))
    for test in (adjusted, half):
        det = np.linalg.det((test[:,1:] - test[:,:1])*4096)
        assert np.min(signs*det) > 1.
    return valid, (root, version, adjusted, pool, ui)


def make(src, dst, baseline, cache, proof):
    if dst.exists() or dst.resolve().is_relative_to(src.resolve()):
        raise ValueError("Use a new sibling candidate directory")
    output = {}
    dst.mkdir()
    cache.mkdir(exist_ok=False)
    screen = json.loads((HERE/'evidence/screen.json').read_bytes())
    buildings = json.loads((HERE.parent/'evidence/evidence.json').read_bytes())['buildings']
    for base, entries in screen.items():
        if not entries[base]['shared_face_ids']:
            continue
        package = buildings[base]
        folder = package['folder']
        tiers = []
        for name, entry in entries.items():
            filename = name + '.fbx'
            source = src / folder / filename
            checksum = package['files'][filename]['sha256']
            if sha256(source.read_bytes()).hexdigest() != checksum:
                raise ValueError(filename)
            ids = entry['shared_face_ids']
            valid, data = derive(source, ids)
            tiers.append((name, np.array(ids)[valid], valid, data))
        if not np.array_equal(tiers[0][2], tiers[1][2]):
            raise ValueError("Mismatched Main and LOD1 eligibility")
        if not tiers[0][2].any():
            continue
        if {p.name for p in (src/folder).iterdir()} != set(package['files']):
            raise ValueError(folder)
        for filename, metadata in package['files'].items():
            if sha256((src/folder/filename).read_bytes()).hexdigest() != metadata['sha256']:
                raise ValueError(filename)
        shutil.copytree(src/folder, dst/folder)
        for name, ids, valid, data in tiers:
            path = dst / folder / (name + '.fbx')
            root, version, adjusted, pool, ui = data
            g = node(root, 'Objects', 'Geometry')
            ui[ids] = len(pool) + np.arange(3*len(ids)).reshape(-1,3)
            node(g, 'LayerElementUV', 'UVIndex').props[0] = array.array('i', ui.ravel().tolist())
            values = np.vstack([pool, adjusted.reshape(-1,2)])
            node(g, 'LayerElementUV', 'UV').props[0] = array.array('d', values.ravel().tolist())
            expected = normalized_digest(root)
            with encode_bin.FBXElem.enable_multithreading_cm():
                encoded = clone(root)
            encode_bin.write(str(path), encoded, version)
            reread, check_version = parse_fbx.parse(str(path))
            assert version == check_version and normalized_digest(reread) == expected
            report = inspect(path, cache)
            with np.load(cache/(name+'.npz')) as new, np.load(baseline/(name+'.npz')) as old:
                for key in ['v','t','n','area']:
                    assert np.array_equal(new[key],old[key])
                changed = np.flatnonzero((new['uv'] != old['uv']).any(axis=(1,2)))
                assert np.array_equal(changed,np.sort(ids))
                assert np.allclose(new['uv'][ids], adjusted, atol=1e-7, rtol=0.)
                assert report['uv_twice_area_under_1e-12'] == entries[name]['below_threshold']-len(ids)
            output[path.name] = {
                'folder':folder, 'before_sha256':package['files'][path.name]['sha256'],
                'after_sha256':sha256(path.read_bytes()).hexdigest(), 'changed_face_ids':ids.tolist(),
                'byte_delta': path.stat().st_size - package['files'][path.name]['bytes'],
                'tree_sha256':expected, 'readback':report
            }
            print(path.name, len(ids), output[path.name]['byte_delta'], flush=True)
    expected = json.loads((HERE/'evidence/readback.json').read_bytes())
    if output != expected:
        raise ValueError("FBX readback did not match the four reference outputs")
    proof.write_text(json.dumps(output,indent=2)+'\n')


if __name__ == '__main__':
    make(*[Path(a) for a in sys.argv[sys.argv.index('--') + 1:]])
