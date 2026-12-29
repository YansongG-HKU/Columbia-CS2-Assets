"""Retest flagged raster cells using independent 3D first-hit samples."""
import numpy as np
from ortho import axes,project,raster
def check(ms,N=512,az=135,el=26,l=0,supersample=7):
    m=ms[l];qs,res,o=project([(m.p,m.t)for m in ms],az,el,N)
    a,_=raster(qs[l],m.t,N,cull=1);b,ids=raster(qs[l],m.t,N,cull=-1)
    rows,cols=np.nonzero(b>a+.002)
    offsets=np.linspace(-.48,.48,supersample)
    d=np.stack(np.meshgrid(offsets,offsets),axis=-1).reshape(-1,2)
    base=np.c_[cols,rows]+.5
    mat=axes(az,el)
    eye=mat[:,2]
    p=o+res*(base[:,None,:]+d)
    pos=p.reshape(-1,2)@mat[:,:2].T+eye*100.
    i,h,_=m.cast(pos,np.broadcast_to(-eye,pos.shape).copy())
    back=(i>=0)&(m.n[i]@eye<0.)
    c=np.arange(len(base))*len(d)+len(d)//2
    return dict(az=az,el=el,pixel_m=res,raster_flags=len(rows),cells=base[:10].tolist(),raster_faces=ids[rows,cols][:10].tolist(),
        rays=len(pos),misses=int((i<0).sum()),center_hits=(pos[c]-eye*h[c,None])[:8].round(5).tolist(),center_rear=int(back[c].sum()),rear=int(back.sum()))
