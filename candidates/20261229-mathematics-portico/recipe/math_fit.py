"""Entry cross sections in metres and a reproducible grade check on identical rays."""
from seat_report import verify as contact,loose,xy
from math_foot import K
from geo import *
def coverage(d,l):
    a=readmesh(d,K,l)
    rows=[]
    for x in (-3.,3.):
        levels=np.linspace(.001,5.599,5601)
        u,z=np.meshgrid(np.linspace(x-.17,x+.17,19),levels)
        p=np.column_stack([u.ravel(),np.full(u.size,-10.),z.ravel()])
        ids,h,b=a.cast(p,np.broadcast_to([0.,1.,0.],p.shape))
        yes=(ids>=0)&(p[:,1]+h<-7.53)
        fail=np.flatnonzero(~yes.reshape(z.shape).all(1))
        runs=[]
        if len(fail):
            for s in np.split(fail,np.flatnonzero(np.diff(fail)>1)+1):runs.append(np.round(levels[[s[0],s[-1]]],6).tolist())
        # At the lower and upper interfaces, test the first vertical hit
        # with an open tolerance around the exact contact station.
        p=xy(x-.41,x+.41,-8.21,-7.39,z=1.198,n=39,m=39)
        f,dep,_=a.cast(p,np.broadcast_to([0.,0.,-1.],p.shape))
        A=xy(x-.25,x+.25,-8.05,-7.55,z=5.479,n=31,m=31)
        g,up,_=a.cast(A,np.broadcast_to([0.,0.,1.],A.shape))
        rows.append(dict(axis=x,frontal=len(h),missing=int((~yes).sum()),miss_height_runs_m=runs,
          downward_1_198=dict(samples=len(p),hit_floor=int(((f>=0)&(abs(dep-1.198)<.00005)).sum())),
          upward_5_479=dict(samples=len(A),hit_abacus=int(((g>=0)&(abs(up-.001)<.00005)).sum()))))
    print(d.name,l,[r['missing']for r in rows],flush=True)
    return rows
def letters(d):
    a=readmesh(d,K,0);groups=loose(a)[1]
    assert len(groups)==11
    pos=np.vstack([a.tri[g].mean(1)for g in groups])
    assert abs(pos[:,1]+8.32).max()<.00005
    ids,h,_=a.cast(pos+[0.,.0001,0.],np.broadcast_to([0.,1.,0.],pos.shape))
    assert (ids>=0).all() and abs(h-.0199).max()<.00004
    assert (a.n[ids,1]<-.9999).all()
    return dict(letters=len(groups),points=len(pos),range_mm=np.round((np.array([h.min(),h.max()])+.0001)*1000,6).tolist())
def verify(d,e,keys=None):
    record=contact(d,e,[K])
    record['cross_sections']={tag:[coverage(root,l)for l in range(3)]for tag,root in [('original',d),('result',e)]}
    record['sign']=letters(e)
    assert all(not r['missing']for level in record['cross_sections']['result']for r in level)
    assert all(not record[K][str(l)]['after']['off_grade_islands']for l in (1,2))
    assert all(not record[K][str(l)]['after']['window']['edges']['interior_over_1mm']for l in range(3))
    assert all(not record[K][str(l)]['underside'][f]for f in ('miss','off_target','wrong_orientation') for l in range(3))
    return record
if __name__=='__main__':
    if len(sys.argv)==3:
        a,b=map(P,sys.argv[1:3])
        for d in [a,b]:
            for l in range(3):
                r=coverage(d,l);print(r[0]['miss_height_runs_m'][:4],flush=True)
        print(letters(b))
    else:savej(sys.argv[3],verify(*map(P,sys.argv[1:3])))
