"""Keep the two entrances, remove the old pane embedded in the new accessible entrance."""
from return_map import *
from precision import overlap
from planeaudit import test
from edge_class import classify
from glass_metrics import measure
H='Columbia/HavemeyerHall'
def shape(d,l,out):
    k=H
    a=Asset(d/'staged',d/'cache',k,j(d/'index.json')[k]['base'],l,'_Win')
    assert len(a.tri)==930
    s=np.arange(924,930);q=a.tri[s]
    b=readmesh(d,k,l)
    group(b)
    portal=[ix for ix in b.groups.values()if np.max(abs(np.r_[bounds(b.tri[ix])]-[-9.884,-18.092,7.404,-8.004,-17.67,10.81]))<.007]
    assert len(portal)==1
    ids=portal[0];lo,hi=bounds(b.tri[ids])
    assert abs((lo[0]+hi[0])*.5-(-8.944))<.0001
    assert np.ptp(q[2:,:,1])<.00004
    g=q.reshape(-1,3)[:,[0,2]];UV=a.q[s].reshape(-1,2)
    A=np.c_[g,np.ones(len(g))]
    mat=np.linalg.lstsq(A,UV,rcond=None)[0]
    assert np.max(abs(A@mat-UV))<.0000001
    x0,z0=g.min(0);x1,z1=g.max(0);x,z=round(float(hi[0]),4),round(float(hi[2]),4)
    assert abs(x+8.004)<.00003 and abs(z-10.81)<.00003
    assert abs(np.r_[x0,z0,x1,z1]-[-8.8,8.1,-7.3,11.2]).max()<.00004
    station=float(q[2:,:,1].mean())
    rail=np.array([[x,z0],[x1,z0],[x1,z1],[x0,z1],[x0,z],[x,z]])
    faces=rail[[[0,1,5],[5,1,2],[5,2,3],[5,3,4]]]
    t=np.stack([faces[:,:,0],np.full((4,3),station),faces[:,:,1]],axis=2)
    assert (normal(t)[:,1]<-.99999).all()
    uv=np.concatenate([faces,np.ones((4,3,1))],axis=2)@mat
    assert ((uv-UV.min(0))>=-1.e-7).all() and ((uv-UV.max(0))<=1.e-7).all()
    prior=sh.union_all(sh.polygons(q[:,:,[0,2]]))
    new=sh.union_all(sh.polygons(faces))
    opening=sh.box(x0,z0,x,z)
    assert new.symmetric_difference(prior.difference(opening)).area<1.e-6
    # The true body, without its window shader, blocks these rays at every tier.
    px,py=np.meshgrid(np.linspace(x0+.001,x-.001,121),np.linspace(z0+.001,z-.001,211))
    p=np.column_stack([px.ravel(),np.full(px.size,-24.),py.ravel()])
    f,h,_=b.cast(p,np.broadcast_to([0.,1.,0.],p.shape))
    assert (f>=0).all() and np.max(p[:,1]+h)<station-.08
    portal_body=Mesh(b.p,b.t[ids])
    ff,hh,_=portal_body.cast(p,np.broadcast_to([0.,1.,0.],p.shape))
    assert (ff>=0).all()and np.max(abs(p[:,1]+hh-lo[1]))<.00005
    assert (portal_body.n[ff,1]<-.99999).all()
    assert (b.n[f,1]<-.2).all()
    W=np.vstack([a.q[:924],uv]);T=np.vstack([a.tri[:924],t]);r=Mesh(T.reshape(-1,3),np.arange(len(T)*3).reshape(-1,3),W)
    zcap=classify(b,r)
    assert not zcap['interior_over_1mm'],zcap
    for typ in ('f4','f2'):
        stats=measure(W.astype(typ).astype('f8'))
        assert stats['intersections']==0 and stats['small']==0,stats
    rec=a.write(out/'edits',s,t,uv,flat(t),sections=[924]*4,eps=1.e-8)
    savej(out/'records'/k/('win-'+str(l)+'.json'),dict(section=rounded([lo,hi]),occluded_m2=round(float(opening.area),6),hits=len(f),
        rear_m=float(station),assigned=rounded(rail),old_planes=sorted(set(np.round(q[:,:,1].ravel(),5).tolist())),export=rec))
    print(k,l,'window',len(W),zcap['interior'],len(f),round(opening.area,6),flush=True)
def course(d,out):
    a=asset(d,H,2)
    drop=list(map(int,ground_caps(a)))
    assert len(drop)==12,len(drop)
    removed=drop+[242,498,499]
    used=~np.isin(np.arange(len(a.t)),removed)
    tiles=Spare(a,a.q[used],1024,5)
    T=[];Q=[];G=[]
    # Two triangles at the rear semicircular roof shared UVs with the other half.
    # Bring the rounded vertices into exact agreement with the adjacent fan.
    roof=a.tri[[498,499]].copy()
    host=a.tri[[x for x in a.groups[57]if x not in (498,499)]].reshape(-1,3)
    for q in roof.reshape(-1,3):
        dist=np.linalg.norm(host-q,axis=1);assert dist.min()<.000009
        q[:]=host[np.argmin(dist)]
    u=uv_rect(roof[:,:,[0,1]])
    v=slot(a,tiles,'roof-underside',roof,u,[498,499],u,[(74,23),(64,19),(48,16),(41,13),(38,11),(32,9),(24,8)])
    T.extend(roof);Q.extend(v);G.extend([57]*2)
    # A west-facing cheek was half a rectangle, and the rear was absent.
    for ids,axis,axes,label in [([240,241],0,[1,2],'cheek'),([238,239],1,[0,2],'back')]:
        q=a.tri[ids].copy();s=a.tri[a.groups[236]]
        old=normal(q[:1])[0];assert abs(old[axis])>.99999
        domain=uv_rect(q[:,:,axes])
        coord=s[:,:,axis].min() if old[axis]>0 else s[:,:,axis].max()
        q[:,:,axis]=coord
        q=q[:,::-1].copy()
        R=np.eye(3);R[axis,axis]=-1.
        v=slot(a,tiles,label,q,domain[:,::-1],ids,domain,[(6,38),(5,30),(4,25),(4,16)],R)
        T.extend(q);Q.extend(v);G.extend([236]*2)
    T,Q=np.array(T),np.array(Q)
    for typ in ('f4','f2'):
        c=overlap(np.vstack([a.q[used],Q]).astype(typ).astype('f8'))
        assert not c['pairs_gt_1e_minus_9'],c
    rec=a.write(out/'edits',removed,T,Q,flat(T),sections=G,eps=1.e-8)
    mat=tiles.save(out/'edits')
    savej(out/'records'/H/'return.json',dict(bottom=drop,atlas=mat,export=rec))
    print(H,'far',rec['after'],flush=True)
def build(d,out):
    for l in (1,0,2):shape(d,l,out)
    course(d,out)
if __name__=='__main__':build(*map(P,sys.argv[1:3]))
