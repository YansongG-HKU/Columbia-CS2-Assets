"""Quantify stair elevation residuals to the same near and middle treads after native re-import."""
from rock_survey import xy,vertical
from geo import readmesh,P,savej,sys,np
K='Columbia/LowMemorialLibrary'
def sample(m,p):
    f,h,w=m.cast(p,np.broadcast_to([0.,0.,-1.],p.shape))
    assert (f>=0).all()and (m.n[f,2]>.5).all()
    return p[:,2]-h
def delta(z):
    return dict(max_abs_mm=round(float(abs(z).max()*1000),5),mean_abs_mm=round(float(abs(z).mean()*1000),5),
        rms_mm=round(float(np.mean(z*z)**.5*1000),5),signed_mean_mm=round(float(z.mean()*1000),5))
def stair(ms):
    res={}
    for label,span in [('lower',(-48.95,48.95,-38.272,-31.89)),('upper',(-12.94,12.94,-28.41,-20.28))]:
        pts=xy(*span,z=7.025,n=39,m=7421)
        a,b,c=[sample(m,pts)for m in ms]
        levels=np.round(b,4)
        r=np.median(levels.reshape(-1,39),axis=1)
        heights=r[np.flatnonzero(abs(np.r_[1.,np.diff(r)])>.005)]
        column=b>6.17
        res[label]=dict(column_base_samples=int(column.sum()),tread_only=delta((b-c)[~column]),
            base_only=delta((b-c)[column])if column.any()else None,xy=list(span),points=len(a),medium_z_m=heights.tolist(),
            near_mid=delta(a-b),mid_far=delta(b-c))
    return res
