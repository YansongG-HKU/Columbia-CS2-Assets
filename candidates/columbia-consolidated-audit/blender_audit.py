"""Blender 4.3 command line: --python blender_audit.py -- directory report.json [npz-cache]."""
from pathlib import Path
from hashlib import sha256
import json
import sys
import re

import bpy
import numpy as np
from io_scene_fbx import parse_fbx


def inspect(path, cache):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1.0
    root, version = parse_fbx.parse(str(path))
    settings = next(x for x in root.elems if x.id == b'GlobalSettings')
    props = next(x for x in settings.elems if x.id == b'Properties70')
    unit = next(x.props[-1] for x in props.elems if x.props[0] == b'UnitScaleFactor')
    objects = next(x for x in root.elems if x.id == b'Objects')
    references = sorted({q.props[0].decode() for e in objects.elems for q in e.elems
                         if q.id.lower() in (b'filename', b'relativefilename') and q.props[0]})
    if any('/' in ref or '\\' in ref or ':' in ref or not (path.parent / ref).is_file()
           for ref in references):
        raise ValueError((path.name, references))
    bpy.ops.import_scene.fbx(filepath=str(path), use_image_search=False)
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    if len(meshes) != 1:
        raise ValueError((path.name, len(meshes)))
    o = meshes[0]
    m = o.data
    m.calc_loop_triangles()
    v = np.array([tuple(o.matrix_world @ x.co) for x in m.vertices])
    t = np.array([tuple(a.vertices) for a in m.loop_triangles], dtype=np.int32)
    n = np.array([tuple(o.matrix_world.to_3x3() @ a.normal) for a in m.loop_triangles])
    uv = np.array([[m.uv_layers.active.data[i].uv[:] for i in tri.loops] for tri in m.loop_triangles])
    area = np.array([tri.area for tri in m.loop_triangles])
    if not all(np.isfinite(x).all() for x in (v, n, uv, area)):
        raise ValueError(path)
    if cache:
        np.savez(cache / (path.stem + ".npz"), v=v, t=t, n=n, uv=uv, area=area)
    return {
        'fbx_version': version, 'unit_cm': unit, 'scale': [round(x, 6) for x in o.scale],
        'mesh': o.name, 'triangles': len(t),
        'bounds_m': [v.min(0).round(5).tolist(), v.max(0).round(5).tolist()],
        'area_under_1e-10_m2': int(np.sum(area < 1e-10)),
        'uv_layers': len(m.uv_layers),
        'uv_twice_area_under_1e-12': int(np.sum(abs(np.linalg.det(uv[:, 1:] - uv[:, :1])) < 1e-12)),
        'uv_bounds': [uv.min((0, 1)).round(6).tolist(), uv.max((0, 1)).round(6).tolist()],
        'fbx_images': references
    }


def audit(directory, out, cache=None):
    directory = directory.resolve()
    if cache:
        cache.mkdir(parents=True, exist_ok=True)
    result = {'blender': bpy.app.version_string, 'unit_system': 'metric', 'buildings': {}}
    for folder in sorted(directory.iterdir()):
        if not folder.is_dir():
            continue
        base, = [x.stem for x in folder.glob('*.fbx') if re.search(r"_\d+x\d+$", x.stem)]
        settings = json.loads((folder / 'settings.json').read_bytes())
        aliases = settings['sharedAssets']
        checks = {}
        for tier in ('', '_LOD1', '_LOD2'):
            for role in ('BaseColor', 'Normal', 'MaskMap', 'ControlMask', 'Emissive'):
                name = base + tier + '_' + role + '.png'
                ref = aliases.get(name, name)
                if not (folder / ref).is_file() or Path(ref).name != ref or not ref.endswith('_' + role + '.png'):
                    raise ValueError((folder, name, ref))
                checks[name] = ref
        files = {x.name: {'bytes': x.stat().st_size, 'sha256': sha256(x.read_bytes()).hexdigest()}
                 for x in sorted(folder.iterdir())}
        result['buildings'][base] = {
            'folder': folder.name, 'bytes': sum(x['bytes'] for x in files.values()),
            'files': files, 'texture_roles': checks
        }
        for path in sorted(folder.glob('*.fbx')):
            files[path.name].update(inspect(path, cache))
        print(base, [(files[base + suffix + '.fbx']['triangles'],
                      files[base + suffix + '.fbx']['bounds_m'][1][2])
                     for suffix in ('', '_LOD1', '_LOD2')], flush=True)
        out.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    audit(*[Path(x) for x in sys.argv[sys.argv.index('--') + 1:]])
