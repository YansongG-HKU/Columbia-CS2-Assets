"""Same-camera CPU z-buffer from Blender FBX readbacks. No external assets."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = 'NA_ColumbiaLowLibrary_13x10'
CENTER = np.array([0, 9, 42.4])
LIGHT = np.array([-.45, -.57, .68])


def raster(data, azimuth, elevation, width, height, span):
    # Each pixel samples the nearest frontmost surface (two-sided).
    yaw, pitch = np.radians([azimuth, elevation])
    right = np.array([np.cos(yaw), np.sin(yaw), 0])
    eye = np.array([np.sin(yaw)*np.cos(pitch), -np.cos(yaw)*np.cos(pitch), np.sin(pitch)])
    up = np.cross(eye, right)
    v, t = data['v'] - CENTER, data['t']
    vis = v[t, 2].max(axis=1) > -5
    tris = t[vis]
    normals = data['n'][vis]
    screen = v @ np.column_stack((right, -up, eye))
    screen[:, :2] = screen[:, :2] * width/span + [width*.5-.5, height*.5-.5]
    depth = np.full((height, width), -np.inf)
    rgb = np.full((height, width, 3), [26, 41, 55], dtype=np.uint8)
    for face, n in zip(screen[tris], normals):
        x0, y0 = np.maximum(0, np.ceil(face[:, :2].min(axis=0)).astype(int))
        x1, y1 = np.minimum((width, height), np.floor(face[:, :2].max(axis=0)).astype(int)+1)
        if x1 <= x0 or y1 <= y0:
            continue
        a, b, c = face
        x, y, z = a
        u, v, f = b - a
        w, h, g = c - a
        det = u*h - v*w
        if abs(det) < 1e-10:
            continue
        yy, xx = np.ogrid[y0:y1, x0:x1]
        i = ((xx-x)*h - (yy-y)*w)/det
        j = ((yy-y)*u - (xx-x)*v)/det
        nz = z + f*i + g*j
        region = depth[y0:y1, x0:x1]
        idx = (nz > region) & (i >= -1e-8) & (j >= -1e-8) & (i+j <= 1+1e-8)
        region[idx] = nz[idx]
        value = .41 + .40*max(np.dot(n, LIGHT), 0) + .16*max(0, np.dot(n, eye))
        rgb[y0:y1, x0:x1][idx] = np.clip(np.array([231, 225, 209])*value, 0, 255)
    return depth, Image.fromarray(rgb)


def main(old, new, evidence):
    evidence.mkdir(parents=True, exist_ok=True)
    near, mid, before, after = [dict(np.load(p / (BASE+s+'.npz'))) for p,s in
                                [(old,''),(old,'_LOD1'),(old,'_LOD2'),(new,'_LOD2')]]
    keep = (before['v'][before['t'], 2] < 42.9).all(axis=1)
    preserved = int(keep.sum())
    assert np.array_equal(before['t'][keep], after['t'][:preserved])
    assert np.array_equal(before['uv'][keep], after['uv'][:preserved])
    assert np.allclose(before['v'][before['t'][keep]], after['v'][after['t'][:preserved]], atol=1e-6)
    top = [raster(d, 0, 90, 256, 256, 6)[0] for d in (near, mid, before, after)]
    y, x = np.ogrid[-127.5:128, -127.5:128]
    region = np.hypot(x, y) * 6/256 < 2.6
    assert all(np.isfinite(z[region]).all() for z in top)
    mae = [float(abs((z-top[1])[region]).mean()) for z in (top[0], top[2], top[3])]
    assert mae[2] < mae[1]
    table = []
    for azimuth in range(0, 360, 45):
        masks = [np.isfinite(raster(d, azimuth, 0, 384, 120, 10)[0])
                 for d in (mid, before, after)]
        old_err, new_err = [int((m != masks[0]).sum()) for m in masks[1:]]
        table.append([azimuth, old_err, new_err])
        assert new_err < old_err
    data = {
        'retained_faces_position_and_uv_checked': preserved,
        'roof_radius_m': 2.6, 'roof_vertical_samples': int(region.sum()),
        'mean_absolute_height_delta_vs_LOD1_m': dict(zip(['main', 'before', 'after'], mae)),
        'silhouette_mismatch_pixels_vs_LOD1': {
            'crop_width_m': 10, 'center_world_m': CENTER.tolist(), 'pixels': [384,120],
            'columns': ['azimuth_deg', 'before', 'after'], 'rows': table
        }
    }
    (evidence / 'low-comparison.json').write_text(json.dumps(data, indent=2) + '\n')
    print(data)
    canvas = Image.new('RGB', (1536, 750), '#101c29')
    pen = ImageDraw.Draw(canvas)

    def label(x, y, text, size, color='#eef1f3', bold=False):
        font = ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf', size)
        pen.text((x, y), text, font=font, fill=color)
    label(25, 19, 'Low Memorial Library     /     Upper dome', 30, bold=True)
    label(25, 67, 'Orthographic detail from Blender FBX readbacks    •    neutral shading    •    10 m field width', 19, '#90abbf')
    for j, (d, title) in enumerate(zip([mid, before, after], ['LOD1 reference', 'LOD2 baseline', 'LOD2 candidate'])):
        x0 = 25 + 500*j
        label(x0, 119, title, 22, '#79d5bf' if j == 2 else '#f8e4b5', True)
        label(x0, 154, f"{len(d['t']):,} triangles     /     {d['v'][:,2].max():.2f} m", 17)
        for row, angle in enumerate([(0,0), (28,16)]):
            img = raster(d, *angle, 960, 438, 10)[1]
            canvas.paste(img.resize((480,219), Image.Resampling.LANCZOS), (x0, 191+228*row))
    label(25, 662, f'Upper roof mean absolute height error against LOD1     {mae[1]*100:.1f} cm  →  {mae[2]*100:.1f} cm', 21, '#79d5bf', True)
    label(25, 707, f'{region.sum():,} vertical samples within r = 2.6 m    •    equivalent cameras in each row    •    offline model review only', 17, '#90abbf')
    canvas.save(evidence / 'low-dome.webp', lossless=True)


if __name__ == '__main__':
    main(*[Path(a) for a in sys.argv[1:]])
