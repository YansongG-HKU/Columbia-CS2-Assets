"""Remove ordinary material bindings from separate CS2 shader layers only."""
import sys,json,re
from fbx_helpers import *
def unbind(path,dest):
    root,ver=parse_fbx.parse(str(path))
    objects=node(root,'Objects');geometry=node(objects,'Geometry');con=node(root,'Connections');defs=node(root,'Definitions')
    keep={b'Geometry',b'Model'};drop={b'Material',b'Texture',b'Video'}
    assert all(x.id in keep|drop for x in objects.elems)
    ids={x.props[0] for x in objects.elems if x.id in drop}
    assert len(ids) and path.stem.endswith(('_Gls','_Win','_Gra','_Wat'))
    objects.elems[:]=[x for x in objects.elems if x.id in keep]
    con.elems[:]=[e for e in con.elems if not any(k in ids for k in e.props[1:3])]
    assert len(con.elems)==2
    defs.elems[:]=[d for d in defs.elems if d.id!=b'ObjectType' or d.props[0] not in drop]
    count=node(defs,'Count')
    count.props[0]=sum(val(c,'Count') for c in defs.elems if c.id==b'ObjectType')
    assert count.props[0]==3
    geometry.elems[:]=[x for x in geometry.elems if x.id!=b'LayerElementMaterial']
    for l in geometry.elems:
        if l.id==b'Layer':l.elems[:]=[x for x in l.elems if x.id!=b'LayerElement' or val(x,'Type')!=b'LayerElementMaterial']
    dest.parent.mkdir(exist_ok=True,parents=True)
    write(root,ver,dest)
    return dict(before=digest(path),after=digest(dest),delta_bytes=dest.stat().st_size-path.stat().st_size,removed_nodes=len(ids))
def main(src,cache,checks,out,report):
    changes={}
    for k,data in json.loads(checks.read_text()).items():
        files=json.loads((cache/k/'reopen.json').read_text())
        for n in data['bindings']:
            base=re.sub('_(Win|Gls|Gra|Wat).fbx$','.fbx',n)
            assert sorted(files[n]['images'])==sorted(files[base]['images'])
            assert files[n]['sha']==digest(src/k/n)
            changes[k+'/'+n]=unbind(src/k/n,out/k/n)
            print(k,n,changes[k+'/'+n]['delta_bytes'],flush=True)
    report.write_text(json.dumps(changes,indent=1)+'\n')
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
