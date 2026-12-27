"""Recompute checkpoint evidence from fresh Blender caches, including the separate six lantern panels and cutouts."""
from pathlib import Path
import sys,numpy as np
from PIL import Image
from components import components,topology
from open_probe import probe
from plate_rays import inspect
from anchor_faces import fbx
from review import j,save
from rays import Mesh,points,samples4
from window_match import measures,support
from palette import sample
from support_scan import tags
from stpaul_base import K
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
def run(old,root,out):
    a=[fbx(old,K,l)[1]for l in range(3)]
    b=[fbx(root,K,l)[1]for l in range(3)]
    w=[fbx(root,K,l,'_Win')[1]for l in range(3)]
    g=[fbx(root,K,l,'_Gls')[1]for l in [0,1]]
    data=dict(prior=[vertical(m)for m in a],current=[vertical(m)for m in b],high=high(b[1],a[2],b[2]),
        lantern=[crown(b[i],g[i])for i in [0,1]],windows=[],exterior_ties=[],windings=[],sampled_same_planes=[])
    for l in range(3):
        assert all(f['correct']==f['samples'] for f in data['current'][l]['stairs'])
        r=data['current'][l]['oculus']
        assert r['samples']==r['unobstructed']
        assert data['current'][l]['base']['first_at_one_m']<100
        n=b[l];q=w[l];c=measures(q,w[0]);d=support(q,n)
        assert not c['no_match_m2'] and not c['different_uv_m2']
        group=list(components(q.p,q.t,.0001));drum=[s for s in group if q.tri[s,:,2].min()>19.]
        assert (len(group),len(drum))==(38,16)
        data['windows'].append(dict(components=len(group),drum=len(drum),uv_against_near=c,support=d))
        rec=topology(n.p,n.t);data['windings'].append(rec)
        assert not rec['wrong_pair'] and not rec['collapsed_edges'] and not rec['repeated_triangles']
        if l==2:assert len(n.t)<=500 and not any(rec.values())
        labels=tags(n.tri,[.001])[0]
        floats=[]
        for k in np.unique(labels):
            t=n.tri[labels==k]
            if t[:,:,2].min()>.2 and np.ptp(t,axis=(0,1)).min()>.001:floats.append([int(k),len(t)])
        data['exterior_ties'].append(dict(excluded='planar lettering and parts at grade',detached=floats))
        r0=inspect(a[l])[0];r1=inspect(n)[0]
        assert not r1['centers_exposed'],(l,r1['largest'][:1])
        data['sampled_same_planes'].append(dict(prior=r0,current=r1))
    combined=[(np.vstack([m.p,g[l].p]),np.vstack([m.t,g[l].t+len(m.p)]))if l<2 else(m.p,m.t)for l,m in enumerate(b)]
    data['combined_with_glass']=probe(combined)[0]['summaries']
    data['clipping']=alpha(b[2],root/'staged'/K/(j(root/'index.json')[K]['base']+'_LOD2_BaseColor.png'))
    save(out,data)
    print(data['clipping'],data['combined_with_glass']['rear_face_first_m2'],flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
