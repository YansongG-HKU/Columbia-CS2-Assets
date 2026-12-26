"""Blender reimport of both the flattened baseline and isolated local candidate."""
import sys
from pathlib import Path
from hashlib import sha256
import json

import bpy
import numpy as np


def snapshot(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path.resolve()), use_image_search=False)
    obj, = [x for x in bpy.context.scene.objects if x.type == 'MESH']
    m = obj.data
    data = sha256()
    for fields in ([x.co[:] for x in m.vertices], [x.vertex_index for x in m.loops],
                   [x.loop_total for x in m.polygons], [x.vector[:] for x in m.corner_normals],
                   *[[x.uv[:] for x in layer.data] for layer in m.uv_layers]):
        data.update(np.asarray(fields).tobytes())
    loaded = {}
    for image in bpy.data.images:
        if image.source == 'FILE':
            file = Path(bpy.path.abspath(image.filepath)).resolve()
            loaded[file.name] = (file.parent == path.parent.resolve() and file.is_file()
                                 and min(image.size) > 0)
    return data.hexdigest(), loaded


def run(original, candidate, changes, report):
    result = {}
    selected = json.loads(changes.read_bytes())
    for file in sorted(candidate.glob('*/*.fbx')):
        if file.name not in selected:
            continue
        other = original / file.relative_to(candidate)
        before, images0 = snapshot(other)
        after, images1 = snapshot(file)
        if before != after or not all(images1.values()):
            raise ValueError((file.name, before, after, images1))
        result[file.name] = {'same_geometry_normals_uv_sha256': before,
                             'unresolved_before': [name for name, ok in images0.items() if not ok],
                             'loaded_after': sorted(images1)}
        print(file.name, result[file.name]['unresolved_before'], flush=True)
    if set(result) != set(selected):
        raise ValueError("Incomplete readback")
    report.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    run(*[Path(s) for s in sys.argv[sys.argv.index('--') + 1:]])
