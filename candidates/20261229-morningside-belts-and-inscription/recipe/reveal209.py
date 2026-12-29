"""Constrain the remaining blocked pane edges to the returns observed in the reimported opaque mesh."""
from frames_rebate import *
from plane_clip import limits,project,validate,sign_ok,triangulate,to_mesh
from cross_ledger import cross
from guard8 import unsafe
from glass_metrics import measure
from ac_double import verify as covered
from reg_witness import windows
def panel(m,w,a,k,i):
    ids=w.groups[i];n=w.n[i]
    assert np.array_equal(ids,a.groups[i])
    pitch=.000010 if k=='Penn/CollegeHall'and i==18 else .000025
    t,Q,lost,stats=project(m,w.tri[ids],w.uv[ids],n,grid=pitch)
    proof=validate(m,w.tri[ids],lost,n,N=19)
    assert proof['valid']and len(t)>0,(k,i,proof)
    source=a.tri[ids];normal0=normal(source)[0];c=source.mean((0,1))
    R=chart(source,normal0)
    x=(source-c)@R
    # Retain every unchanged corner exactly. The profile is derived from
    # the intersection of the current body and the original panel.
    q=(t-c)@R
    vertices=x.reshape(-1,2)
    d=np.linalg.norm(q[:,:,None,:]-vertices,axis=3)
    keep=d.min(2)<.000050
    q[keep]=vertices[d.argmin(2)[keep]]
    X=np.c_[x.reshape(-1,2),np.ones(x.size//2)]
    A=np.linalg.lstsq(X,a.q[ids].reshape(-1,2),rcond=None)[0]
    residual=float(abs(X@A-a.q[ids].reshape(-1,2)).max())
    assert residual<.000001
    uv=np.dstack([q,np.ones(q.shape[:2])])@A
    assert sign_ok(uv) and not unsafe(uv).any(),(k,i,len(t))
    T=c+q@R.T
    assert np.min(normal(T)@normal0)>.999999
    stats.update(affine_error=residual,step_m=pitch,original_count=len(ids),count=len(T),
        closure=proof,diff_mm=round(float(abs(T-t).max()*1000.),6))
    return T,uv,lost,stats
def adjust(d,out,k,l):
    m=readmesh(d,k,l);w=readmesh(d,k,l,'_Win')
    limits(m);group(w)
    a=raw(d,k,l,'_Win')
    drop=[];new=[];Q=[];keys=[];crops={}
    X=cross(m,w)
    assert not X[1]
    for i,_,_ in X[0]:
        t,uv,lost,c=panel(m,w,a,k,i)
        drop.extend(w.groups[i]);new.extend(t);Q.extend(uv);keys.extend([int(i)]*len(t))
        crops[int(i)]=c
    if not drop:return
    keep=np.setdiff1d(np.arange(len(w.t)),drop)
    q=np.vstack([a.q[keep],Q])
    assert sign_ok(q) and all(not measure(q.astype(p).astype('f8'))['intersections']for p in ['f4','f2'])
    rec=a.write(out/'edits',drop,new,Q,None,keys,1.e-7)
    rec.update(trims=crops)
    savej(out/'records'/k/(str(l)+'-glass.json'),rec)
    print(k,l,len(crops),rec['before'],rec['after'],round(sum(t['trim']for t in crops.values()),7),flush=True)
def crop(d,out,k):
    for l in [0,1,2]:adjust(d,out,k,l)
if __name__=='__main__':
    crop(P(sys.argv[1]),P(sys.argv[2]),sys.argv[3])
