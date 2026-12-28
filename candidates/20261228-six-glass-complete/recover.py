"""Replay only the 12 checked glass members, from the recorded archival checkout."""
from pathlib import Path, PurePosixPath
import hashlib
import io
import json
import runpy
import sys
import zipfile

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
decode = runpy.run_path(str(BASE / '20261227-hamilton-terrace-and-west-wing' / 'delta.py'))['decode']

def check(b, n, h):
    if len(b) != n or hashlib.sha256(b).hexdigest() != h:
        raise ValueError(f"Member has wrong size or SHA-256. Expected {h}")
    return b

def member(root, name):
    rel = PurePosixPath(name)
    path = (root / rel).resolve()
    if rel.is_absolute() or '..' in rel.parts or root not in path.parents:
        raise ValueError(name)
    return path

def recover(archive, dest):
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(dest)
    evidence = json.loads((HERE / 'members.json').read_text('utf8'))
    proof = json.loads((BASE / '20261228-six-glass-verification' / 'glass.json').read_text('utf8'))
    records = {row['file']: row for row in proof['records']}
    if set(records) != set(evidence['sources']) or len(records) != 12:
        raise ValueError('glass register mismatch')
    output = {}
    for name, row in records.items():
        src = evidence['sources'][name]
        raw = b''.join(check(member(archive, p['path']).read_bytes(), p['bytes'], p['sha256'])
                       for p in src['inputs'])
        if 'member' in src:
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                items = [a for a in z.infolist() if a.filename == src['member']]
                if len(items) != 1 or items[0].file_size != src['bytes']:
                    raise ValueError(name)
                raw = z.read(items[0])
        raw = check(raw, src['bytes'], src['sha256'])
        for phase in row['chain']:
            p = member(BASE, phase['stage'] + '/patches/' + row['asset'] + '/' + name + '.zst')
            patch = p.read_bytes()
            if hashlib.sha256(patch).hexdigest() != phase['delta']:
                raise ValueError(p)
            raw = check(decode(raw, patch), phase['bytes'], phase['sha'])
        current = row['active']
        output[member(dest, row['asset'] + '/' + name)] = check(raw, current['bytes'], current['sha'])
    if len(output) != 12 or sum(map(len, output.values())) != evidence['bytes']:
        raise ValueError('incomplete')
    dest.mkdir(parents=True)
    for path, raw in output.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as out:
            out.write(raw)
        check(path.read_bytes(), len(raw), hashlib.sha256(raw).hexdigest())
    print(f'{len(output)} FBX in {dest}. Validate with verify.mjs before use.')

if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('python recover.py ARCHIVE_CHECKOUT NEW_DIRECTORY')
    recover(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
