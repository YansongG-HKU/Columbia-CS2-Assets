"""Verify bilinear texel support on the full triangles including binary16 rounding."""
from pathlib import Path
import json
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent


def bounds(uv, level):
    # Bounding box of bilinear texels at the specified mip, mapped back to mip zero.
    n = 4096 >> level
    xy = uv * [n, -n] + [-.5, n-.5]
    low = np.floor(xy.min(axis=1)).astype(int) << level
    high = (np.floor(xy.max(axis=1)).astype(int) + 2) << level
    return np.column_stack((low, high))


def proof(tree, oldcache, newcache, output):
    rows = json.loads((HERE/'evidence/readback.json').read_bytes())
    results = {}
    samples = []
    for filename, record in rows.items():
        folder = tree / record['folder']
        aliases = json.loads((folder/'settings.json').read_bytes())['sharedAssets']
        name = Path(filename).stem
        ids = record['changed_face_ids']
        with np.load(oldcache/(name+'.npz')) as old, np.load(newcache/(name+'.npz')) as new:
            before, after = old['uv'][ids], new['uv'][ids]
        both = np.concatenate((before, after), axis=1)
        both = np.concatenate((both, both.astype(np.float16).astype(float)), axis=1)
        result = {}
        for role in ('BaseColor', 'Normal', 'ControlMask', 'MaskMap', 'Emissive'):
            alias = name+'_'+role+'.png'
            with Image.open(folder / aliases.get(alias, alias)) as image:
                assert image.size == (4096,4096)
                pixels = np.asarray(image)
            center = np.floor(before[:,0]*[4096,-4096]+[0,4096]).astype(int)
            if role == 'BaseColor' and '_LOD1' not in name:
                x,y = center[0]
                samples.append((name, int(ids[0]), pixels[y,x,:3].tolist(),
                                (before[0]*[4096,-4096]+[0,4096]-[x,y]),
                                (after[0]*[4096,-4096]+[0,4096]-[x,y])))
            count = 0
            for level in (0,1,2):
                for (x,y),(l,t,r,b) in zip(center, bounds(both,level)):
                    assert 0 <= l < r <= 4096 and 0 <= t < b <= 4096
                    assert np.all(pixels[t:b,l:r] == pixels[y,x]), (name,role,level,x,y)
                    count += 1
            result[role] = count
        results[name] = result
    print(results)
    (output/'support.json').write_text(json.dumps(results,indent=2)+'\n')
    # Diagram drawn from measured UV coordinates over the constant source swatch colour.
    canvas = Image.new('RGB',(1090,670),'#102336')
    pen = ImageDraw.Draw(canvas)

    def label(x,y,s,size,color='#ebf2f6',bold=False):
        font = ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',size)
        pen.text((x,y),s,font=font,fill=color)
    label(30,22,'UV detail     /     4096 px source atlas',30,bold=True)
    label(30,71,'Original swatch colour   •   1 square = 1 texel   •   matched UV crop in each row',19,'#9db8cf')
    label(322,115,'Original point',19,bold=True)
    label(700,115,'Candidate triangle',19,bold=True)
    for k,(name,idx,color,old,new) in enumerate(samples):
        y0 = 156 + k*229
        label(30,y0+30,name.split('_')[1],24,bold=True)
        label(30,y0+77,'Main triangle '+str(idx),17)
        label(30,y0+111,'RGB   '+', '.join(map(str,color)),17,'#9db8cf')
        for x0,points in ((320,old),(700,new)):
            pen.rectangle([x0,y0,x0+342,y0+190],fill=tuple(color))
            g=tuple(max(0,c-23) if c>130 else c+23 for c in color)
            for x in range(0,343,19):
                pen.line([x0+x,y0,x0+x,y0+190],fill=g)
            for y in range(0,191,19):
                pen.line([x0,y0+y,x0+342,y0+y],fill=g)
            polygon=[tuple(q) for q in (points*19+[x0+171,y0+95])]
            pen.line(polygon+[polygon[0]],fill='#70fad7',width=3)
            for x,y in polygon:
                pen.ellipse((x-4,y-4,x+4,y+4),fill='#70fad7',outline='#102336')
    label(30,615,'60 triangles   /   5 maps   /   full bilinear support checked at box-filter mips 0, 1, 2',19,'#70fad7')
    canvas.save(output/'swatch.webp',lossless=True)


if __name__ == '__main__':
    proof(*[Path(a) for a in sys.argv[1:]])
