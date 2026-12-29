"""Library masonry. Use integer 0.1 mm stations so each source rectangle can be checked exactly."""
from low_solid import units,P,K,asset,np,Counter,group,normal
from collections import defaultdict
import shapely as sh
from rays import bary
from precision import orient
from surface import topology,flat
def grid(D):
    rows=np.array(list(D),'i4')
    dims=[np.unique(np.r_[rows[:,i],rows[:,i+3]])for i in range(3)]
    u=np.array([len(t)for t in dims])
    ranges=np.stack([np.searchsorted(dims[i%3],rows[:,i])for i in range(6)],1)
    # Only the north-south family of planes has a balanced sweep everywhere.
    k=1
    S=np.zeros(u,dtype='i2')
    for v,r in zip(rows,ranges):
        s=v[6+k]
        if not s:continue
        assert r[k]==r[k+3]
        S[r[0]:r[3],r[1],r[2]:r[5]]-=s
    S.cumsum(axis=1,out=S,dtype='i2')
    assert S.min()==0 and (S[:,-1,:]==0).all() and S.max()<100
    return S>0,rows,ranges,dims
def surface(mask,x,y):
    # Strip runs are joined exactly before triangulation to avoid artificial stations.
    tag=np.diff(mask.astype('i1'),axis=1,prepend=np.zeros((len(mask),1),'i1'),append=np.zeros((len(mask),1),'i1'))
    a,b=np.where(tag==1);c,e=np.where(tag==-1)
    assert (a==c).all()
    pairs=sh.box(x[a],y[b],x[a+1],y[e])
    poly=sh.coverage_union_all(pairs) if len(pairs)==1 else sh.union_all(pairs)
    poly=poly.simplify(0.)
    area=((x[a+1]-x[a]).astype('i8')*(y[e]-y[b])).sum()
    assert poly.is_valid and abs(poly.area-area)<.01
    return poly
def facets(shape):
    T=sh.constrained_delaunay_triangles(shape)
    ys=sh.get_coordinates(T).reshape(-1,4,2)[:,:3]
    assert len(ys)and abs(abs(orient(ys)).sum()*.5-shape.area)<max(1.e-4,shape.area*1.e-10)
    return ys
def flatten(t,ax,point,side):
    xyz=np.zeros((len(t),3,3))
    xyz[:,:,(ax+1)%3]=t[:,:,0];xyz[:,:,(ax+2)%3]=t[:,:,1];xyz[:,:,ax]=point
    inv=orient(t)*side<0.
    xyz[inv]=xyz[inv,::-1]
    return xyz*1.e-4,inv
def project_uv(a,ix,ax,x,poly):
    other=((ax+1)%3,(ax+2)%3)
    pairs=np.rint(a.tri[ix]*1.e4)
    plain=pairs[:,:,other];old=a.q[ix]
    U=np.c_[plain.reshape(-1,2),np.ones(6)]
    mat=np.linalg.lstsq(U,old.reshape(-1,2),rcond=None)[0]
    error=float(np.max(abs(U@mat-old.reshape(-1,2))))
    def project(t,q):
        T,rev=flatten(t,ax,x[ax],x[6+ax])
        q[rev]=q[rev,::-1]
        return T,q
    if error<1.e-6:
        t=facets(poly)
        T,Q=project(t,t@mat[:2]+mat[2])
        return T,Q,error,0
    parts=[]
    for i in (0,1):
        r=sh.intersection(poly,sh.Polygon(plain[i]))
        if r.area<.00001:continue
        shapes=[v for v in sh.get_parts(r)if v.area>0]
        for shape in shapes:
            t=facets(shape)
            s=bary(np.broadcast_to(plain[i],(len(t)*3,3,2)),t.reshape(-1,2)).reshape(-1,3,3)
            assert np.min(s)>-1.e-6
            parts.append(project(t,s@old[i]))
    t,q=[np.vstack(x)for x in zip(*parts)]
    return t,q,0.,1
