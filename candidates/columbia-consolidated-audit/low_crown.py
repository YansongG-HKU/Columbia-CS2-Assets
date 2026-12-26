"""Independent Low Library upper dome LOD2 candidate. Run with Blender 4.3.2."""
import array
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys

import numpy as np
from io_scene_fbx import parse_fbx, encode_bin

sys.path.insert(0, str(Path(__file__).resolve().parent))
from localize import clone, normalized_digest
from blender_audit import inspect

BASE = 'NA_ColumbiaLowLibrary_13x10'
SOURCE = [
    '5506d0c80923b5c90213f1b641198b8aac84461758f714d77af18ad94d73df8b',
    'f71420b5c56caedde39a14a8725c9d1d1b512b8fb44dcbcd5d6a7fa1ed843c14',
    'e861a03898192809bd0be2955ab395f80cdfd493b3f5151cb9dcd6f2a7d1143a'
]


def node(root, *ids):
    for id_ in ids:
        root = next(x for x in root.elems if x.id == id_.encode())
    return root


def join(u, v):
    """Triangulate two concentric CCW rings, sharing the ring seam."""
    i = j = 0
    while i < len(u) or j < len(v):
        outer, inner = u[i % len(u)], v[j % len(v)]
        if (i+1)*len(v) <= (j+1)*len(u):
            i += 1
            yield (outer, u[i % len(u)], inner)
        else:
            j += 1
            yield (outer, v[j % len(v)], inner)


def boundary(triangles):
    edges = Counter((min(i, j), max(i, j)) for a, b, c in triangles
                    for i, j in ((a, b), (b, c), (c, a)))
    assert max(edges.values()) == 2
    return {ij for ij, count in edges.items() if count == 1}


def unit(x):
    return x / np.linalg.norm(x, axis=1, keepdims=True)


def update(source, destination, evidence, cache):
    if destination.exists() or destination.resolve().is_relative_to(source.resolve()):
        raise ValueError("Use an empty sibling path")
    files = [source / (BASE + suffix + '.fbx') for suffix in ('', '_LOD1', '_LOD2')]
    if [sha256(p.read_bytes()).hexdigest() for p in files] != SOURCE:
        raise ValueError("Low Library FBX mismatch")
    shutil.copytree(source, destination)
    target = destination / files[-1].name
    root, version = parse_fbx.parse(str(target))
    g = node(root, 'Objects', 'Geometry')
    vertices = np.array(node(g, 'Vertices').props[0]).reshape(-1, 3)
    polys = np.array(node(g, 'PolygonVertexIndex').props[0]).reshape(-1, 3)
    polys[:, 2] = ~polys[:, 2]
    uv = np.array(node(g, 'LayerElementUV', 'UV').props[0]).reshape(-1, 2)
    ui = np.array(node(g, 'LayerElementUV', 'UVIndex').props[0]).reshape(-1, 3)
    normal = np.array(node(g, 'LayerElementNormal', 'Normals').props[0]).reshape(-1, 3)
    ni = np.array(node(g, 'LayerElementNormal', 'NormalsIndex').props[0]).reshape(-1, 3)
    replace = (vertices[polys, 2] > 42.9).any(axis=1)
    top = np.flatnonzero(vertices[:, 2] > 42.9)
    assert replace.sum() == 70 and len(top) == 24
    rim = np.setdiff1d(polys[replace], top)
    assert len(rim) == 24 and np.allclose(vertices[rim, 2], 41.4)
    center = vertices[rim, :2].mean(axis=0)
    xy = vertices[rim, :2] - center
    angles = np.arctan2(xy[:, 1], xy[:, 0])
    rim = rim[np.argsort(np.round(angles, 5) % (2*np.pi))]
    # Reuse the outer border of the existing planar UV island, including its exact seam.
    rim_uv = {i: u for i, u in zip(polys[replace].flat, ui[replace].flat) if i in rim}
    border = uv[[rim_uv[i] for i in rim]]
    plane = np.column_stack((vertices[rim, :2], np.ones(24)))
    transform = np.linalg.lstsq(plane, border, rcond=None)[0]
    assert np.max(abs(plane @ transform - border)) < 1e-6
    # Radii and heights are vertices present on both of the higher-detail crowns.
    profile = [(12, 2.70, 42.15), (12, 2.60, 42.90), (12, 1.5384, 43.1686),
               (8, .22, 43.32), (8, .04, 43.57)]
    for f in files[:2]:
        hi, _ = parse_fbx.parse(str(f))
        pv = np.array(node(hi, 'Objects', 'Geometry', 'Vertices').props[0]).reshape(-1, 3)
        radius = np.linalg.norm(pv[:, :2] - center, axis=1)
        for count, r, z in profile:
            assert np.sum((abs(radius-r) < .001) & (abs(pv[:, 2]-z) < .001)) >= count
    rings = [rim]
    points = []
    for count, r, z in profile:
        theta = np.arange(count) * (2*np.pi/count)
        points.extend(np.column_stack((np.cos(theta)*r + center[0],
                                       np.sin(theta)*r + center[1], np.full(count, z))))
    # Reuse the 24 removed top vertex IDs, append only the difference.
    ids = np.r_[top, np.arange(len(vertices), len(vertices)+len(points)-len(top))]
    v = np.vstack((vertices, points[len(top):]))
    v[top] = points[:len(top)]
    uv_ids = dict(rim_uv)
    uv_ids.update(zip(ids, np.arange(len(uv), len(uv) + len(ids))))
    new_uv = np.column_stack((v[ids, :2], np.ones(len(ids)))) @ transform
    uv2 = np.vstack((uv, new_uv))
    faces = []
    offset = 0
    for count, r, z in profile:
        rings.append(ids[offset:offset+count])
        faces.extend(join(rings[-2], rings[-1]))
        offset += count
    cap = rings[-1]
    faces.extend((cap[0], cap[i], cap[i+1]) for i in range(1, len(cap)-1))
    new = np.array(faces)
    assert boundary(new) == boundary(polys[replace])
    tris = np.vstack((polys[~replace], new))
    nuvi = np.array([[uv_ids[i] for i in face] for face in new])
    a, b, c = v[new].transpose(1, 0, 2)
    normals = unit(np.cross(b-a, c-a))
    assert np.min(normals[:, 2]) > 0
    # Use smooth shading within each band and sharp transitions between profile bands.
    shade = []
    bands = np.repeat(np.arange(6), [36, 24, 24, 20, 16, 6])
    for face, k in zip(new, bands):
        for i in face:
            same = (bands == k) & (new == i).any(axis=1)
            shade.append(normals[same].sum(axis=0))
    shade = unit(np.array(shade))
    st = uv2[nuvi]
    delta = st[:, 1:] - st[:, :1]
    assert np.min(np.linalg.det(delta)) > 1e-12
    tangents = np.linalg.solve(delta, v[new][:, 1:] - v[new][:, :1])[:, 0].repeat(3, axis=0)
    tangents = unit(tangents - shade * (shade*tangents).sum(axis=1, keepdims=True))
    bitangents = np.cross(shade, tangents)
    edge_refs = {}
    for idx, face in enumerate(tris):
        for k, u in enumerate(face):
            w = face[(k+1) % 3]
            edge_refs.setdefault((min(u, w), max(u, w)), idx*3+k)
    tris[:, 2] = ~tris[:, 2]

    def put(keys, values):
        field = node(g, *keys.split('/'))
        field.props[0] = array.array(field.props[0].typecode, np.asarray(values).ravel().tolist())

    put('Vertices', v)
    put('PolygonVertexIndex', tris)
    put('Edges', list(edge_refs.values()))
    put('LayerElementUV/UV', uv2)
    put('LayerElementUV/UVIndex', np.vstack((ui[~replace], nuvi)))
    put('LayerElementNormal/Normals', np.vstack((normal, shade)))
    put('LayerElementNormal/NormalsIndex',
        np.r_[ni[~replace].ravel(), np.arange(len(normal), len(normal)+len(shade))])
    for role, vec in [('Tangent', tangents), ('Binormal', bitangents)]:
        key = f'LayerElement{role}/{role}s'
        old = np.array(node(g, *key.split('/')).props[0]).reshape(-1, 9)
        put(key, np.vstack((old[~replace], vec.reshape(-1, 9))))
    expected = normalized_digest(root)
    with encode_bin.FBXElem.enable_multithreading_cm():
        updated = clone(root)
    encode_bin.write(str(target), updated, version)
    check, ver = parse_fbx.parse(str(target))
    if ver != version or normalized_digest(check) != expected:
        raise ValueError("Re-encoding changed additional fields")
    cache.mkdir(parents=True, exist_ok=False)
    report = {'source_main_mid_far': SOURCE, 'removed_triangles': int(replace.sum()),
              'replacement_triangles': len(new), 'shared_boundary_edges': len(rim),
              'profile_N_radius_height': profile, 'before_fbx_bytes': files[-1].stat().st_size,
              'candidate_fbx_bytes': target.stat().st_size,
              'candidate_sha256': sha256(target.read_bytes()).hexdigest(),
              'readback': inspect(target, cache)}
    assert report['readback']['area_under_1e-10_m2'] == 0
    assert report['readback']['uv_twice_area_under_1e-12'] == 0
    evidence.write_text(json.dumps(report, indent=2) + '\n')
    print(report)


if __name__ == '__main__':
    update(*[Path(s) for s in sys.argv[sys.argv.index('--') + 1:]])
