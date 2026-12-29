"""Evaluate the same 380 x 271 rays over the entire retained north door fanlight."""
from geo import *
from dodge_return import K
from uv_match import canonical
from grade_witness import span
def plate(a,w):
    X,Z=np.meshgrid(span(-17.5,-15.5,380),span(3.25,4.6,271))
    p=np.c_[X.ravel(),np.full(X.size,13.),Z.ravel()];n=np.broadcast_to([0.,-1.,0.],p.shape)
    f,q,_=w.cast(p,n);g,v,_=a.cast(p,n)
    live=f>=0
    assert (g[live]>=0).all()and live.sum()>65000
    viewer=live&(v>q+.00001)
    upper=live&(p[:,2]>3.95);lower=live&(p[:,2]<3.95)
    f0,r,_=a.cast(p[live]+(q[live]+.00004)[:,None]*n[live],n[live])
    return viewer,dict(grid=len(live),in_pane=int(live.sum()),upper=int(upper.sum()),lower=int(lower.sum()),
        visible_above_lintel=int((upper&viewer).sum()),visible_below_lintel=int((lower&viewer).sum()),
        station_m=np.percentile(13.-q[live],[0,50,100]).round(6).tolist(),
        through_missing=int((f0<0).sum()),back_range_mm=np.round([r.min()*1000+.04,r.max()*1000+.04],4).tolist())
def check(old,new):
    result={}
    for name,d in [('before',old),('after',new)]:
        prev=None;rr={}
        for l in range(3):
            a=readmesh(d,K,l);w=readmesh(d,K,l,'_Win')
            assert canonical(w.uv)==canonical(readmesh(old,K,l,'_Win').uv)
            obs,report=plate(a,w)
            if name=='after':
                assert not report['visible_below_lintel'] and report['visible_above_lintel']>28000
                assert np.max(np.abs(np.array(report['back_range_mm'])-5.5))<.015
            if prev is not None:report['visibility_changed_vs_previous_lod']=int((prev!=obs).sum())
            prev=obs;rr[str(l)]=report
        result[name]=rr
    return result
if __name__=='__main__':
    for s,r in check(*map(P,sys.argv[1:3])).items():
        for l,q in r.items():print(s,l,q['visible_above_lintel'],q['visible_below_lintel'],q.get('visibility_changed_vs_previous_lod'),q['back_range_mm'])
