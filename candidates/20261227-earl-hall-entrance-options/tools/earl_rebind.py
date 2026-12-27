"""Finalize the long-stair derivative in its own 3x6 namespace, including all texture nodes.
Keep all eight actual FBX files and the five shared LOD1 settings."""
from fbx_helpers import parse_fbx,write,digest
from review import save,j
from pathlib import Path
import sys,shutil
K='Columbia/EarlHall'
def rename(name):return name.replace('NA_EarlHall_3x5','NA_EarlHall_3x6')
def change(tree):
    for i,(typ,val) in enumerate(zip(tree.props_type,tree.props)):
        if typ==ord('S') and b'EarlHall_3x5' in val:
            tree.props[i]=val.replace(b'EarlHall_3x5',b'EarlHall_3x6')
    for v in tree.elems:change(v)
def convert(root,out):
    r=j(root/'index.json')[K];src=root/'staged'/K
    assert r['base']=='NA_EarlHall_3x5'
    dest=out/'staged'/K;dest.mkdir(parents=True,exist_ok=False)
    for n,h in r['final'].items():
        a=src/n;b=dest/rename(n);assert digest(a)==h
        if n.endswith('.fbx'):
            tree,v=parse_fbx.parse(str(a))
            change(tree)
            write(tree,v,b)
        elif n=='settings.json':
            b.write_text(rename(a.read_text()))
        else:shutil.copyfile(a,b)
    assert len(list(dest.glob('*.png')))==10 and len(list(dest.glob('*.fbx')))==8
    z=j(dest/'settings.json')['sharedAssets']
    assert len(z)==5 and all(('_3x6_LOD1_'in n and '_3x6_'in p and (dest/p).is_file())for n,p in z.items())
    save(out/'index.json',{K:dict(base=rename(r['base']),final={f.name:digest(f)for f in sorted(dest.iterdir())})})
if __name__=='__main__':convert(*map(Path,sys.argv[1:3]))
