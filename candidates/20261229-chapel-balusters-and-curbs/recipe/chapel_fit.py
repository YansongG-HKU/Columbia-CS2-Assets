"""Check real stair treads, drum, roof outline, independent glass, both sides of each rail and all four rims."""
from solid_audit import *
from chapel_shell import K
from edge_zone import zone
from opaque_base import texture
from palette import sample
from PIL import Image
def cast(m,o,v):
    return m.cast(o,np.broadcast_to(np.asarray(v,dtype=float),o.shape))
def sample_z(m,x,y,h,up=False):
    o=np.broadcast_arrays(x,y,np.array(h))
    p=np.stack(o,axis=-1).reshape(-1,3);s=1. if up else -1.
    i,d,_=cast(m,p,[0.,0.,s])
    return np.where(i<0,np.nan,h+s*d)
def delta(x,y):
    valid=np.isfinite(x)&np.isfinite(y)
    return dict(samples=len(x),missing=int((~valid).sum()),abs_m_p50_p90_p95_p99_max=np.percentile(abs(x[valid]-y[valid]),[50,90,95,99,100]).round(6).tolist())
def vertical(m):
    # Keep the first hidden course below the inspection band in the ray test.
    steps=[]
    for i in range(4):
        x,y=np.meshgrid(np.linspace(-7.52,7.52,83),-23.45+i*.45+np.linspace(.02,.43,11))
        h=sample_z(m,x,y,1.38)
        steps.append(dict(expected=.25*(i+1),samples=len(h),correct=int(np.sum(abs(h-.25*(i+1))<.001))))
    x,z=np.meshgrid(np.linspace(-.89,.89,51),np.linspace(-.89,.89,51))
    inside=x*x+z*z<=.83**2
    p=np.c_[x[inside],np.full(inside.sum(),-21.),z[inside]+16.6]
    idx,d,b=cast(m,p,[0.,1.,0.])
    visible=(idx>=0)&(p[:,1]+d> -16.499)
    ring=dict(samples=len(p),unobstructed=int(visible.sum()))
    X,Y=np.meshgrid(np.linspace(-12.82,12.82,321),np.linspace(-16.22,21.47,633))
    z=sample_z(m,X,Y,-.71,True)
    footprint=dict(samples=len(z),at_grade=int(np.sum(abs(z)<.001)),first_at_one_m=int(np.sum(abs(z-1.)<.0001)))
    return dict(stairs=steps,oculus=ring,base=footprint)
def crown(m,g):
    group=next(x for x in components(m.p,m.t,.0001)if len(x)==48 and abs(m.tri[x,:,2].min()-28.874)<.001)
    together=np.vstack([m.tri[group],g.tri])
    shell=topology(together.reshape(-1,3),np.arange(together.size//3).reshape(-1,3),.00012)
    assert len(g.t)==12 and not any(shell.values()),shell
    return dict(body_faces=len(group),glass_faces=len(g.t),merged=shell)
def high(a,b,c):
    report={}
    for label,origin,rs,ang in [('dome',-.95,(2.1,7.53),(0,360)),('apse',15.35,(.2,5.9),(1,179))]:
        theta,r=np.meshgrid(np.linspace(*np.radians(ang),301),np.linspace(*rs,200))
        x=np.cos(theta)*r;y=origin+np.sin(theta)*r
        T,O,N=[sample_z(m,x,y,40.) for m in [a,b,c]]
        report[label]=dict(center_y_m=origin,radii_m=rs,degrees=ang,grid=[301,200],prior=delta(T,O),current=delta(T,N))
        assert report[label]['current']['abs_m_p50_p90_p95_p99_max'][2]<.2 and report[label]['current']['missing']==0
    return report
def alpha(m,base):
    pixels=np.asarray(Image.open(base));assert pixels.shape==(1024,1024,4)
    def check(o,v):
        ids,d,w=cast(m,o,v);assert min(ids)>=0
        uv=m.sample(ids,w);a=sample(pixels,uv,'BaseColor')[:,3]
        return a>127.5
    report={}
    for sign in [-1,1]:
        for y,Y in [(-17.,-8.),(7.,21.)]:
            X,V=np.meshgrid(np.linspace(13.27,15.33,25)*sign,np.linspace(y+.31,Y-.31,121))
            n=X.size
            void=check(np.c_[X.ravel(),V.ravel(),np.ones(n)],[0.,0.,-1.])
            T=np.linspace(.03,.97,161)
            a,b=13.075*sign,15.525*sign;c,d=y+.075,Y-.075
            pts=[]
            for p,q in [([a,c],[b,c]),([b,c],[b,d]),([b,d],[a,d]),([a,d],[a,c])]:
                pts.extend(np.array(p)+np.subtract(q,p)*T[:,None])
            borders=check(np.c_[np.array(pts),np.ones(len(pts))],[0.,0.,-1.])
            report[str((sign,y))]=dict(empty_samples=n,false_fill=int(void.sum()),rim_samples=len(pts),rim_visible=int(borders.sum()))
            assert not void.any()
    # Probe centres of the real turned balusters and the gaps in between them.
    coords=np.r_[np.arange(-19,-1),np.arange(2,20)]*.45
    spaces=np.r_[np.arange(-19,-2),np.arange(2,19)]*.45+.225
    for tag,x in [('posts',coords),('gaps',spaces)]:
        X,Z=np.meshgrid(x,np.linspace(10.57,11.07,11))
        a=check(np.c_[X.ravel(),np.full(X.size,-24.),Z.ravel()],[0.,1.,0.])
        report[tag]=dict(samples=len(a),visible=int(a.sum()))
    return report
def side_tests(m,img,after):
    rows=[]
    for idx in range(3):
        if idx:
            values=-21.05+np.arange(10)*.45
            gap=values[:-1]+.225
            k=0;base=[-9.,9.][idx-1]
        else:
            values=np.r_[np.arange(-19,-1),np.arange(2,20)]*.45
            gap=np.r_[np.arange(-19,-2),np.arange(2,19)]*.45+.225
            k=1;base=-21.70
        for s in (-1,1):
            # Approach from each side without shooting through the opposite elevation.
            results={}
            for label,samples in [('posts',values),('empty',gap)]:
                t,h=np.meshgrid(samples,np.linspace(10.50,11.15,19))
                p=np.zeros((t.size,3));p[:,k]=base+1.02*s;p[:,1-k]=t.ravel();p[:,2]=h.ravel()
                ix,d,w=cast(m,p,np.eye(3)[k]*-s)
                valid=(ix>=0)&(d<1.9)
                a=sample(img,m.sample(ix,w),'BaseColor')[:,3]
                ok=valid&(a>127.5)
                if after:assert ok.sum()==(len(ok) if label=='posts' else 0),(idx,s,label,ok.sum())
                results[label]=dict(samples=len(ok),visible=int(ok.sum()))
            rows.append(dict(line=idx,side=s,**results))
    return rows
def tiers(d,after):
    mesh=[readmesh(d,K,i)for i in range(3)]
    g=[readmesh(d,K,i,'_Gls')for i in range(2)]
    field=[vertical(m)for m in mesh]
    for level in field:
        assert all(a['correct']==a['samples']for a in level['stairs'])
        assert level['oculus']['samples']==level['oculus']['unobstructed']
        assert level['base']['first_at_one_m']<100
    m=mesh[-1];img=texture(d,K,2)
    checks=alpha(m,img)
    if after:
        assert all(not r['false_fill'] and r['rim_visible']==r['rim_samples']for r in checks.values()if 'rim_visible'in r)
        assert checks['posts']['visible']==396 and checks['gaps']['visible']==0
    profiles=side_tests(m,np.asarray(Image.open(img)),after)
    return dict(tiers=field,masked=checks,two_sided=profiles,lantern=[crown(mesh[i],g[i]) for i in range(2)])
def verify(d,e):
    result=collect(d,e,K,tiers)
    result['profiles']=high(readmesh(e,K,1),readmesh(d,K,2),readmesh(e,K,2))
    assert not any(result['after'][name]['visible']for name in ['views60','views133'])
    for l,t in [(0,'_Gls'),(1,'_Gls'),(2,'_Win')]:
        x,y=[readmesh(f,K,l,t)for f in [d,e]]
        assert np.array_equal(x.tri,y.tri)and np.array_equal(x.uv,y.uv)
    for tag,path in [('before',d),('after',e)]:
        r=[zone(path,K,n,m,check=tag=='after')for n,m in [(508,29),(917,31)]]
        result[tag]['supplementary']=r
        if tag=='after':assert all(int(u)<=100 for item in r for u in item['edge_zone_per_axis_um'])
    return json.loads(json.dumps(result))
