"""Return the existing lettering to the portico fascia. No redrawing or new text."""
from sign_guard import occupied,E
from frames_rebate import raw
from geo import *
from reveal_study import loose
from plane_clip import sign_ok
from guard8 import unsafe
from PIL import Image
import shapely as sh
def tiles(d,n):
    tree=occupied(d)
    S=28
    x,y=np.meshgrid(np.arange(0,4096-S+1,S),np.arange(0,4096-S+1,S))
    x=x.ravel();y=y.ravel()
    boxes=sh.box(x/4096,y/4096,(x+S)/4096,(y+S)/4096)
    used,_=tree.query(boxes,predicate='intersects')
    ii=np.setdiff1d(np.arange(len(x)),np.unique(used))
    bases=np.c_[x[ii],y[ii]]
    ix,iy=np.meshgrid(np.arange(5,24),np.arange(5,24))
    rx,ry=bases[:,0,None]+ix.ravel(),bases[:,1,None]+iy.ravel()
    score=np.zeros(len(bases))
    targets={'BaseColor':[139,126,106],'ControlMask':[255,0,0,255],'Emissive':[0,0,0,255],'MaskMap':[0,0,0,25],'Normal':[128,128,255]}
    observations={}
    for tag,color in targets.items():
        name=j(d/'index.json')[E]['base']+'_'+tag+'.png'
        with Image.open(d/'staged'/E/name)as im:
            assert im.size==(4096,4096)
            c=np.array(im)[4095-ry,rx]
        observations[tag]=c
        delta=np.abs(c-color)
        score+=np.max(delta,axis=(1,2))*(.12 if tag=='MaskMap' else 2 if tag=='Normal' else 1)
        if tag in ('MaskMap','Emissive','ControlMask'):
            score[np.any(delta[:,:,:3]>0,axis=(1,2))]=1e9
    keep=np.argsort(score,kind='stable')[:n]
    stats={tag:[a[keep].min((0,1)).tolist(),a[keep].max((0,1)).tolist()]for tag,a in observations.items()}
    print('relief',n,len(ii),round(max(score[keep]),3),stats,flush=True)
    assert len(keep)==n and score[keep].max()<43
    return bases[keep]+S//2,stats
def perimeter(d,l):
    m=readmesh(d,E,l)
    a=raw(d,E,l)
    mask,sets=loose(m);ix=np.flatnonzero(~mask)
    assert len(sets)==16 and len(ix)==183
    t=a.tri[ix]
    assert np.max(abs(t[:,:,1]+21.78))<.00002
    assert (m.n[ix,1]<-.99999).all()
    polygon=np.rint(t*1.e5).astype('i8')
    edges={}
    for r,v in enumerate(polygon):
        for j0 in range(3):
            j1=(j0+1)%3
            edge=(tuple(v[j0]),tuple(v[j1]))
            inv=edge[::-1]
            if inv in edges:del edges[inv]
            else:
                assert edge not in edges
                edges[edge]=[t[r,j1],t[r,j0]]
    p=np.asarray(list(edges.values()))
    u,v=p[:,0],p[:,1]
    # Median target depth comes from the underlying wall. Check the corners
    # and the whole front, not just bounding boxes.
    pts=np.vstack([p.reshape(-1,3),t.mean(1)])
    f,h,_=m.cast(pts+[0.,.0001,0.],np.broadcast_to([0.,1.,0.],pts.shape))
    assert (f>=0).all()and mask[f].all()and np.max(abs(h+.0001-.030))<.000016
    r=np.array([0.,.03035,0.])
    sides=np.stack([np.stack([u,v,v+r],1),np.stack([u,v+r,u+r],1)],1).reshape(-1,3,3)
    assert len(edges)==205
    return a,ix,sides,dict(points=len(pts),groups=len(sets),min_mm=round((h.min()+.0001)*1000.,6),max_mm=round((h.max()+.0001)*1000.,6))
def relief(d,out):
    tile,paint=tiles(d,205)
    for l in (0,1):
        a,ix,t,record=perimeter(d,l)
        lengths=np.linalg.norm(t[::2,1]-t[::2,0],axis=1)
        half=np.rint(lengths*27).clip(2,6)
        q=np.broadcast_to(np.array([[-1,-1],[1,-1],[1,1],[-1,1]]),(len(tile),4,2)).copy()
        q[:,:,0]=q[:,:,0]*half[:,None];q[:,:,1]*=2
        v=(tile[:,None]+q)/4096.
        uv=v[:,[[0,1,2],[0,2,3]]].reshape(-1,3,2)
        assert sign_ok(uv)and not unsafe(uv).any()
        pieces=np.concatenate([a.tri[ix],t])
        info=a.write(out/'edits',ix,pieces,np.concatenate([a.q[ix],uv]),np.concatenate([a.n[ix],flat(t)]),None,1.e-7)
        info.update(front=ix.tolist(),side_triangles=len(t),paint=paint,support=record)
        print(l,info['after'],info['after_topology'],flush=True)
        savej(out/'records'/E/(str(l)+'-type.json'),info)
if __name__=='__main__':relief(*map(P,sys.argv[1:3]))
