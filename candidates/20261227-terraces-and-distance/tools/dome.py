"""Transfer only Low's surveyed radial changes, never the synthetic survey foundation."""
from pathlib import Path
import sys,numpy as np
from surface import *
from review import j,save
from rays import unit
K='Columbia/LowMemorialLibrary'
def tune(a,shifts,out):
    p=a.p
    radius=np.linalg.norm(p[:,:2]-[0,9],axis=1)
    moves=np.zeros(len(p))
    for r,z,h in shifts:
        ids=(abs(p[:,2]-z)<.0001)&(abs(radius-r)<.10)
        assert ids.sum()==(24 if a.level==2 else 96),(r,z,h,ids.sum())
        assert 0<h<.702
        moves[ids]=h
    displacement=moves[a.t]
    changed=np.any(displacement!=0,axis=1)
    t=a.tri[changed]
    dz=displacement[changed]
    xy=t[:,:,0:2]
    mat=xy[:,1:]-xy[:,:1]
    assert abs(np.linalg.det(mat)).min()>1e-6
    g=np.linalg.solve(mat,(dz[:,1:]-dz[:,:1])[...,None]).transpose(0,2,1)
    new=p.copy();new[:,2]+=moves
    assert np.array_equal(p.min(0),new.min(0)) and np.array_equal(p.max(0),new.max(0))
    n=a.n[changed]
    m=n.copy()
    m[:,:,:2]-=g*n[:,:,2:3]
    m=unit(m)
    dots=np.sum(unit(n)*m,axis=2)
    assert np.min(np.sum(m*flat(new[a.t[changed]]),axis=2))>.01
    old=list(tangent_data(a.g))
    if old:
        t,b=[v[1][changed]@a.R for v in old]
        side=np.einsum('ijk,ijk->ij',np.cross(n,t),b)
        assert np.min(abs(side))>.2,np.min(abs(side))
        tx=t.copy();tx[:,:,2]+=(t[:,:,:2]*g).sum(2)
        tx=unit(tx-np.sum(m*tx,axis=2,keepdims=True)*m)
        ty=np.cross(m,tx)*np.sign(side[:,:,None])
        for (name,ar),v in zip(old,(tx,ty)):
            ar[changed]=v@a.inv;replace(a.g,name,ar)
    full=a.n.copy();full[changed]=m
    indexed(a.g,'LayerElementNormal/Normals','LayerElementNormal/NormalsIndex',full@a.inv)
    replace(a.g,'Vertices',new@a.inv)
    dest=out/K/a.name
    dest.parent.mkdir(parents=True,exist_ok=True)
    write(a.root,a.version,dest)
    return dict(source_sha=digest(a.f),final_sha=digest(dest),rings_radius_z_dz=shifts,
        before_after_bound_equal=True,moved_points=int(np.count_nonzero(moves)),changed_triangles=int(changed.sum()),
        max_normal_angle_deg=round(float(np.rad2deg(np.arccos(dots.clip(-1.,1.))).max()),5))
def run(src,docs,out):
    prev=docs/'20261121-low-library-lidar-crown'
    all_lod=docs/'20261121-low-library-crosslod'
    j0=j(all_lod/'plan.json')
    arr=[(r['radius_m'],r['old_height_m'],r['rise_m']) for r in j0['rings']]
    far=j(prev/'fbx-plan.json')
    c=j(all_lod/'shoulder-plan.json')
    remote=[(4.60,41.4,far['rise_4_6']),(8.82,39.4,far['rise_8_82']),(c['raw_anchor_radius_m'],36.90,c['rise_11_72'])]
    row=j(src/'index.json')[K]
    report={}
    for level in range(3):
        a=Asset(src/'staged',src/'cache',K,row['base'],level)
        assert digest(a.f)==row['final'][a.name]
        report[a.name]=tune(a,arr if level<2 else remote,out/'edits')
        print(a.name,report[a.name]['moved_points'])
    save(out/'shift.json',report)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
