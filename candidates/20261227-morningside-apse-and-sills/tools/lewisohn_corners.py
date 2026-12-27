"""Split normals on near-tangent faces of the simplified window hardware.
Every geometry, UV and unrelated normal stays byte-equivalent after parsing."""
from narrow_sides import *
def run(root,dest):
    k=K
    a=Asset(root/'staged',root/'cache',k,j(root/'index.json')[k]['base'],1)
    m,n=data(root,k,1)
    mask,new=split(m,n);old=normals(a.g)
    assert mask.sum()==1073 and not tangent_data(a.g)
    # Recompute in the original local FBX frame, preserving the corner sequence.
    q=old.copy();face=normal(a.raw[a.t[mask]])
    q[mask]=face[:,None]
    assert np.min(((q[mask]@a.R)*new[mask]).sum(-1))>.9999
    indexed(a.g,'LayerElementNormal/Normals','LayerElementNormal/NormalsIndex',q)
    out=dest/'edits'/k/a.name;out.parent.mkdir(parents=True,exist_ok=True)
    assert not out.exists()
    write(a.root,a.version,out)
    tree,version=parse_fbx.parse(str(out));g=node(tree,'Objects/Geometry')
    assert np.array_equal(ids_array(g),a.t) and np.array_equal(field(g,'Vertices',3),a.raw)
    assert np.array_equal(normals(g),q) and np.array_equal(q[~mask],old[~mask]) and np.array_equal(a.q,map_uv(g))
    info=dict(changed=int(mask.sum()),old=digest(a.f),new=digest(out),input=a.f.stat().st_size,output=out.stat().st_size,
           corners_at_risk=int((np.sum(n*m.n[:,None],2)<.03).sum()),indices=np.where(mask)[0].tolist())
    save(dest/'records'/(k+'.json'),info);print(k,info['changed'],info['output']-info['input'])
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
