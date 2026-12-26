"""Near/mid body eligibility from unmodified Blender geometry and actual 4096 PNGs."""
import sys
import json
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROLES = ['BaseColor', 'Normal', 'ControlMask', 'MaskMap', 'Emissive']


def key(triangle):
    return tuple(sorted(tuple(p) for p in triangle.round(5)))


def screen(tree, cache, report):
    buildings = json.loads((HERE.parent / 'evidence/evidence.json').read_bytes())['buildings']
    rows = {}
    for base, info in buildings.items():
        if not info['files'][base+'.fbx']['uv_twice_area_under_1e-12']:
            continue
        folder = tree / info['folder']
        shared = json.loads((folder / 'settings.json').read_bytes())['sharedAssets']
        result = rows[base] = {}
        common = []
        for tier in ['', '_LOD1']:
            body = base + tier
            with np.load(cache / (body + '.npz')) as d:
                p = d['v'][d['t']]
                uv = d['uv']
            signed = np.linalg.det(uv[:, 1:] - uv[:, :1])
            singular = np.flatnonzero(abs(signed) < 1e-12)
            point = np.flatnonzero((np.ptp(uv, axis=1) == 0).all(axis=1))
            centers, inverse = np.unique(uv[point, 0], axis=0, return_inverse=True)
            inverse = inverse.ravel()
            x, y = np.floor(centers*[4096,-4096] + [-.5,4095.5]).astype(int).T
            ok = np.ones((2, len(centers)), bool)
            counts = {}
            for role in ROLES:
                alias = body + '_' + role + '.png'
                with Image.open(folder / shared.get(alias, alias)) as im:
                    assert im.size == (4096, 4096)
                    im = np.asarray(im)
                mask = np.array([[xi >= r and yi >= r and xi+1+r < 4096 and yi+1+r < 4096 and
                                  np.all(im[yi-r:yi+2+r, xi-r:xi+2+r] == im[yi,xi])
                                  for xi, yi in zip(x, y)] for r in (0,8)])
                counts[role] = [int(row[inverse].sum()) for row in mask]
                ok &= mask
            hits = point[ok[1, inverse]]
            common.append({key(p[i]): int(i) for i in hits})
            result[body] = {
                'below_threshold': len(singular), 'exact_point': len(point),
                'other_tiny_but_nonzero': int(np.count_nonzero(signed[singular])),
                'point_coordinates': len(centers), 'uniform_2px_and_18px_by_map': counts,
                'uniform_2px_all': int(ok[0, inverse].sum()), 'uniform_18px_all': len(hits),
            }
        both = sorted(set(common[0]) & set(common[1]))
        for tier, mapping in zip(('', '_LOD1'), common):
            result[base+tier]['shared_face_ids'] = [mapping[k] for k in both]
        print(base, result[base]['uniform_18px_all'], result[base+'_LOD1']['uniform_18px_all'], len(both), flush=True)
    report.write_text(json.dumps(rows, indent=2) + '\n')


if __name__ == '__main__':
    screen(*[Path(s) for s in sys.argv[1:]])
