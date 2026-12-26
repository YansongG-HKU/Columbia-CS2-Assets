"""Check all 19 archived folders and decoded PNGs against the independent deltas."""
from pathlib import Path
import json
import sys
import zipfile

from PIL import Image

from apply import BASE, DOME, digest, read


def verify(tree, archives):
    result = {}
    for base, info in read('evidence.json')['buildings'].items():
        folder = tree / info['folder']
        package = archives / (info['folder'] + '.zip')
        files = info['files']
        if base == BASE:
            c = read('crown.json')
            files[DOME].update(c['readback'], sha256=c['candidate_sha256'], bytes=c['candidate_fbx_bytes'])
        if set(files) != {p.name for p in folder.iterdir()}:
            raise ValueError(folder)
        with zipfile.ZipFile(package) as archive:
            names = {f'{folder.name}/{name}' for name in files}
            if len(archive.namelist()) != len(names) or set(archive.namelist()) != names:
                raise ValueError(package)
            for name, item in files.items():
                f = folder / name
                data = f.read_bytes()
                if (len(data) != item['bytes'] or digest(data) != item['sha256']
                        or data != archive.read(f'{folder.name}/{name}')):
                    raise ValueError(name)
                if f.suffix == '.png':
                    with Image.open(f) as image:
                        image.load()
                        if image.format != 'PNG':
                            raise ValueError(f)
        result[base] = {
            'zip': package.name, 'zip_sha256': digest(package.read_bytes()),
            'zip_bytes': package.stat().st_size,
            'folder_bytes': sum(v['bytes'] for v in files.values()),
            'fbx_count': sum(x.endswith('.fbx') for x in files),
            'png_count': sum(x.endswith('.png') for x in files),
            'body_triangles': [files[base+s+'.fbx']['triangles'] for s in ('','_LOD1','_LOD2')],
            'uv_twice_area_under_1e-12': sum(x.get('uv_twice_area_under_1e-12', 0) for x in files.values())
        }
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    verify(*[Path(x) for x in sys.argv[1:]])
