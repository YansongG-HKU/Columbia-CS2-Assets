"""Portico window. Use the same 6 UV triangles on a flat near pane and on both far backing depths."""
from campus_panes import *
def change(d,out,n=28,num=72):
    k='Columbia/HavemeyerHall'
    meshes=[readmesh(d,k,l,'_Win')for l in range(3)]
    models=[native(d,k,l)for l in range(3)]
    bodies=[readmesh(d,k,l)for l in range(3)]
    groups=[group(m)for m in meshes]
    ref=meshes[0]
    old=models[0]
    inactive=ref.groups[430];rect=ref.groups[178];assert len(inactive)==13 and len(rect)==2
    removed=np.union1d(inactive,rect)
    remain=np.setdiff1d(np.arange(len(ref.t)),removed)
    absent,children=diffidx(ref,meshes[2]);assert np.array_equal(absent,removed)and len(children)==11
    far=models[2];source=old.tri[rect]
    raw=far.tri[children]
    z=raw[:,:,1]
    assert np.max(abs(np.unique(z.round(4))-[-18.132,-17.868]))<.0001
    front=raw[z.mean(1)<-18];back=raw[z.mean(1)>-18]
    # The far model has one rectangular projection and one L-shaped region around it.
    lo,hi=bounds(source);cut=front.max((0,1))
    assert abs(cut[0]+8.224)<.0001 and abs(cut[2]-10.55)<.0001
    edge_u=(cut[0]-lo[0])/(hi[0]-lo[0]);edge_v=(cut[2]-lo[2])/(hi[2]-lo[2])
    pts=np.array([[0.,0.],[edge_u,0.],[edge_u,edge_v],[0.,edge_v],[1.,0.],[1.,1.],[0.,1.]])
    triangles=np.array([[0,1,2],[0,2,3],[2,1,4],[2,4,5],[2,5,6],[2,6,3]])
    topo=pts[triangles]
    tex=old.q[rect];u0=tex.min((0,1));u1=tex.max((0,1))
    q=u0+topo*(u1-u0)
    assert float(sh.symmetric_difference(domains(tex),domains(q)).area)<1e-12
    assert np.max(abs((source[:,:,[0,2]]-lo[[0,2]])/(hi-lo)[[0,2]]-(tex-u0)/(u1-u0)))<1e-6
    for l,m in enumerate(meshes):
        b=models[l];body=bodies[l];keys={r:i for i,r in enumerate(rows(m.uv))}
        p=[];u=[];v=[]
        for i,r in zip(remain,rows(ref.uv[remain])):
            j0=keys[r];ix=np.linalg.norm(ref.uv[i,:,None]-m.uv[j0,None,:],axis=2).argmin(1)
            assert np.array_equal(m.uv[j0,ix],ref.uv[i])
            p.append(b.tri[j0,ix]);u.append(b.q[j0,ix]);v.append(b.n[j0,ix])
        xyz=np.zeros((6,3,3));xyz[:,:,[0,2]]=lo[[0,2]]+topo*(hi-lo)[[0,2]]
        occluded={}
        if l<2:
            assert np.array_equal(ref.uv,m.uv)
            xyz[:,:,1]=b.tri[rect][:,:,1].mean()
            occluded=visibility(body,m,inactive,n,num)
            assert not sum(occluded['exposures'])
            orig=[(rect,xyz)]
        else:
            xyz[:2,:,1]=front[:,:,1].mean();xyz[2:,:,1]=back[:,:,1].mean()
            orig=[(children[z.mean(1)<-18],xyz[:2]),(children[z.mean(1)>-18],xyz[2:])]
        checks=[]
        for ids,t in orig:
            old0=b.tri[ids]
            darea=sh.symmetric_difference(domains(old0[:,:,[0,2]]),domains(t[:,:,[0,2]])).area
            span=float(np.max(abs(old0[:,:,1]-t[0,0,1])))
            checks.append(dict(previous=ids.tolist(),new_count=len(t),projected_difference_m2=darea,depth_difference_m=span))
            assert darea<.0001 and span<.00004,(darea,span)
            assert np.min(normal(t)@normal(old0)[0])>.9999
        current=np.vstack([p,xyz]);maps=np.vstack([u,q]);norm=np.vstack([v,flat(xyz)])
        layer=soup(current,maps)
        hits=classify(body,layer);support1=support(layer,body)
        oldhits=classify(body,m)
        print(k,l,len(m.t),'to',len(current),checks,hits,flush=True)
        assert hits['interior']<=oldhits['interior']
        for dt in ['f4','f2']:assert overlap(maps.astype(dt).astype('f8'))['pairs_gt_1e_minus_9']==0
        rec=b.write(out/'edits',np.arange(len(b.t)),current,maps,norm,eps=1e-9)
        savej(out/'records'/(k+f'-{l}.json'),dict(export=rec,projected=checks,occlusion=occluded,old_edges=oldhits,new_edges=hits,backing=support1))
