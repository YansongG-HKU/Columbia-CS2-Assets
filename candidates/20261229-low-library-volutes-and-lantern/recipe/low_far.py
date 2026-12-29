"""Fit Low Library's far eaves and entrance to measured medium stations. Keep the surveyed dome."""
from low_windows import *
from low_rect import sh,facets
from low_parts import clusters,test,topology,cover
from geo import asset,j,savej
from rock_survey import vertical
def crest():
    xy=np.array([[-17,-16],[17,-16],[17,-6],[29.25,-6],[29.25,24],[15,24],[15,38.25],[-15,38.25],[-15,24],[-29.25,24],[-29.25,-6],[-17,-6]],'f8')
    change=(np.sign(xy-np.roll(xy,1,axis=0))+np.sign(np.roll(xy,-1,axis=0)-xy))[:,[1,0]]*[1.,-1.]
    concave=np.isin(np.arange(12),[2,5,8,11])
    return xy,change,concave
def strip(a,b):
    out=[]
    for i in range(len(a)):
        for t in (np.stack([a[i-1],a[i],b[i]]),np.stack([b[i],b[i-1],a[i-1]])):
            if np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))>.000001:out.append(t)
    return np.array(out)
def upper(x,margin=.1,arm=.6,drift=0.,base=23.70):
    a,w,corner=crest()
    mask=np.isclose(x[:,:,2],23.95,atol=3.e-5)
    i,j0=cKDTree(a).query(x[mask,:2])
    assert i.max()<.0001
    ext=np.c_[a+w*np.where(corner,drift,margin)[:,None],np.full(12,23.95)]
    low=np.c_[a,np.full(12,base)];low[corner]=ext[corner]
    inner=np.c_[a-w*arm,np.full(12,22.85)]
    x[mask]=low[j0]
    rim=strip(low,ext);roof=strip(ext,inner)
    bottom=facets(sh.Polygon(inner[:,:2]))
    neg=orient(bottom)<0.
    bottom[neg]=bottom[neg,::-1]
    slope=np.dstack([bottom,np.full((len(bottom),3),22.85)])
    assert len(slope)==10 and len(rim)==16 and len(roof)==24
    return x,np.vstack([rim,roof,slope])
def survey(d,relief=.10,reach=.6,corner=0.,h=23.70,drum=15.5,attic=1):
    a=asset(d,K,2);w=layer(d,2);g=group(a)
    x=a.tri.copy();r=normal(x)
    roof=(g==0)&(x[:,:,2].min(1)>22.7)
    assert sum(roof)==50
    # Keep the axis-aligned stations shared by the body and its roof exact.
    x[g==0]=x[g==0].round(4)
    x[~roof],new=upper(x[~roof],relief,reach,corner,h)
    if attic:
        # First lip of the attic, using the existing medium cap as the upper limit.
        ids=(g==351)
        t=x[ids].round(4)
        t[:,:,0]*=17.25/17.
        t[:,:,1][t[:,:,1]<-19.8]=-20.15
        t[:,:,2][t[:,:,2]>23.6]=23.80
        x[ids]=t
        x[(g==361)&(x[:,:,1].min(1)<-21.1),:,:]=x[(g==361)&(x[:,:,1].min(1)<-21.1),:,:].round(4)
        y=x[:,:,1]
        y[(g[:,None]==361)&(y<-21.1)]=-21.25
    # Move the eight wall facets under the dome only. The high copper profile remains bit-for-bit intact.
    sel=(g[:,None]==114)&(x[:,:,2]<30.2)
    axis=[0.,9.]
    x[sel,:2]=axis+(x[sel,:2]-axis)*(drum/16.)
    assert np.array_equal(x[(g[:,None]==114)&(x[:,:,2]>32.)],a.tri[(g[:,None]==114)&(x[:,:,2]>32.)])
    return np.vstack([x[~roof],new]),np.r_[g[~roof],np.repeat(1000,len(new))]
from scipy.spatial import cKDTree
def shift_panes(d,drum=15.5):
    n,m,u,ids,rec=windows(d)
    top=ids>60
    m[top]+=normal(m[top])[:,None]*(drum-16.)
    return m,u
