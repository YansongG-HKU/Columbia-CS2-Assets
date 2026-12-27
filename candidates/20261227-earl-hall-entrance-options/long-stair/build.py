"""Build only the optional, independently named 3x6 derivative. Input is the
verified 3x5 tree produced by the parent candidate. Write to a fresh directory."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from delta import safe,members,readfile,require,decode,sha
KEY='Columbia/EarlHall'
def get(name):return json.loads((HERE/name).read_text())
def build(src,dst):
    a=get('basis.json');b=get('index.json')[KEY];z=get('patches.json')
    src=src/KEY
    require(a['base']=='NA_EarlHall_3x5' and b['base']=='NA_EarlHall_3x6',KEY)
    require(a['final']==members(src),'supply the exact 3x5 parent candidate')
    require(len(a['final'])==len(b['final'])==19 and set(z)<=set(b['final']),KEY)
    dst.mkdir(exist_ok=False,parents=True)
    out=dst/KEY
    out.mkdir(parents=True)
    for n,h in b['final'].items():
        f=safe(n);donor=f.replace('_3x6','_3x5')
        require(donor in a['final'] and (f=='settings.json' or f.startswith(b['base'])),f)
        data=readfile(src/donor)
        if f in z:
            patch=readfile(HERE/'patches'/(f+'.zst'))
            require(sha(patch)==z[f]['sha'] and len(patch)==z[f]['bytes'],f)
            data=decode(data,patch)
        require(sha(data)==h,f)
        (out/f).write_bytes(data)
    require(members(out)==b['final'],KEY)
    aliases=json.loads((out/'settings.json').read_text())['sharedAssets']
    require(len(aliases)==5 and all('_3x6_LOD1_'in k and v in b['final']and k not in b['final']for k,v in aliases.items()),KEY)
    print('Optional 3x6 derivative, separate project only. 19 files verified. Editor not run.')
if __name__=='__main__':build(*map(Path,sys.argv[1:3]))
