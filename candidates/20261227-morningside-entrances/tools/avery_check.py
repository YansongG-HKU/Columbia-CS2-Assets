"""Regression tests on Blender re-imported files and their own PNGs. No placement or daylight claim."""
from pathlib import Path
import sys,numpy as np
from anchor_faces import fbx
from review import save,j
from avery_courses import K
from masked_lod import group
from support_scan import tags
from stpaul_check import sample_z
from components import topology,components
from plate_rays import inspect
from bake_far import texels
from chart import area2
from glass_metrics import measure
from window_match import measures,support
from texel_triage import one
from PIL import Image
from stpaul_check import cast
from palette import sample
def staircase(m,rgb):
    records=[]
    for x in [-1.7492,2.2492]:
        def shoot(y,z):
            p=np.c_[np.full(y.size,x-.17),y.ravel(),z.ravel()]
            i,d,w=cast(m,p,[1.,0.,0.])
            live=(i>=0)&(d<.32)
            f=m.sample(i[live],w[live])
            a=sample(rgb,f,'BaseColor')[:,3]
            mask=live.copy();mask[live]=a>127.5
            return [len(mask),int(mask.sum())]
        y=np.linspace(-15.43,-12.109,301)
        top=np.interp(y,[-15.5172,-12.0424],[2.856,4.5934])
        r=dict(rail=shoot(y,top),gap=shoot(y,top-.7),post0=shoot(np.full(201,-15.5172),np.linspace(.02,2.81,201)),post1=shoot(np.full(201,-12.0424),np.linspace(1.72,4.55,201)))
        records.append(r)
    return records

def test(m):
    legs=tags(m.tri,[.0012])[0]
    detached=0;windows=0;rev=0
    for i in np.unique(legs):
        sub=m.tri[legs==i]
        if sub[:,:,2].min()>.125 and np.ptp(sub,axis=(0,1)).min()>.045:detached+=1
    for g in components(m.p,m.t,.0001):
        t=m.tri[g]
        if len(g)==32 and np.ptp(t,axis=(0,1)).min()<.0001 and 8.08<t[:,:,2].min()<8.11:
            windows+=1
            rev+=int(np.sum(m.n[g]@(t.mean((0,1))-[.25,1.24,0])<0))
    area=inspect(m)[0]
    s=[]
    for x0,x1,y0,y1 in [(-22.4,-8.8,-7.70,-7.4),(9.15,22.3,-7.70,-7.4),(-22.4,22.5,9.86,10.205),(-22.75,-22.43,-7.,9.),
                       (-2.8,3.3,10.255,14.79)]:
        X,Y=np.meshgrid(np.linspace(x0,x1,231),np.linspace(y0,y1,21))
        h=sample_z(m,X,Y,-.68,True);ok=abs(h+.238)<.007
        s.append([len(h),int(ok.sum())])
    stairs=[]
    for i in range(4):
        X,Y=np.meshgrid(np.linspace(-1.542,2.,99),-15.184+.714*i+np.linspace(.025,.689,13))
        h=sample_z(m,X,Y,1.38)
        stairs.append([len(h),int((abs(h-(i+1)*.3332)<.0001).sum())])
    X,Y=np.meshgrid(np.linspace(4.84,11.639,183),np.linspace(-12.16,-10.52,57))
    h=sample_z(m,X,Y,1.861)
    z=1.666*(11.674-X.ravel())/(11.674-4.8196)
    d=abs(h-z)
    return dict(above_grade_parts=detached,arches=windows,inward_arch_triangles=rev,
        exposed_pairs=area['centers_exposed'],exposed_pairs_area_m2=area['area_of_exposed_pairs_m2'],
        grade=s,stairs=stairs,ramp=dict(samples=len(d),matched_1cm=int((d<.01).sum()),
        missing=int((~np.isfinite(h)).sum()),p95_error_m=round(float(np.nanpercentile(d,95)),6)))
def check_heads(win):
    out=[]
    for x,h in [(-4.51,7.14),(.25,6.9972),(5.01,7.14)]:
        x0=np.linspace(x-1.417,x+1.417,103)
        def rays(lo,hi):
            X,Z=np.meshgrid(x0,np.linspace(lo,hi,85))
            f,d,_=cast(win,np.c_[X.ravel(),np.full(X.size,-8.7),Z.ravel()],[0,1.,0])
            return [int(X.size),int(((f>=0)&(d<1.)).sum())]
        lower=rays(2.765,h-.005);upper=rays(h+.005,8.085)
        out.append(dict(center=x,cover_z=h,in_masonry=lower,in_opening=upper))
    return out
def run(old,new,dest):
    result=dict(prior=[],current=[],uv=[],win=[],topology=[])
    near=fbx(new,K,0,'_Win')[1]
    for l in range(3):
        prior=fbx(old,K,l)[1];b,im=group(new,K,l)
        result['prior'].append(test(prior))
        info=test(b)
        result['current'].append(info)
        assert not info['exposed_pairs'] and not info['above_grade_parts'],info
        assert not info['inward_arch_triangles'] and (info['arches']==21 if l<2 else info['arches']==0)
        assert all(a==b1 for a,b1 in info['grade']+info['stairs'])
        assert info['ramp']['p95_error_m']<.002 and not info['ramp']['missing']
        q=b.uv.astype('f8');q2=q.astype('f2').astype('f8')
        u=measure(q);u2=measure(q2)
        for check in (u,u2):assert not check['small'] and not check['intersections'],check
        assert np.all(area2(q)*area2(q2)>0)
        colour=one(new,K,j(new/'index.json')[K],l)
        S=colour['res'][0];v=texels(q,S)
        low=np.bincount(v[v>=0],minlength=len(q)).min()
        assert low>0
        if l<2:
            assert np.array_equal(q,q2)
            assert not colour['black'][0]
        result['uv'].append(dict(tris=len(q),fp32=u,fp16=u2,min_centres=int(low),png=colour))
        win=fbx(new,K,l,'_Win')[1]
        c=measures(win,near);d=support(win,b)
        assert np.array_equal(win.uv,near.uv)
        assert len(win.t)==435 and not c['no_match_m2'] and not c['different_uv_m2']
        assert not d['no_match_m2'] and not d['behind_by_1cm_m2'] and not d['coplanar_within_1mm_m2']
        assert d['near_backing_within_5cm_m2']==d['total_m2']
        head=check_heads(win)
        for group1 in head:
            assert group1['in_masonry'][1]==0
            assert group1['in_opening'][0]==group1['in_opening'][1]
        result['win'].append(dict(uv=c,back=d,heads=head,prior=check_heads(fbx(old,K,l,'_Win')[1])));top=topology(b.p,b.t)
        result['topology'].append(top)
        if l==2:
            assert len(b.t)<=500 and not any(top.values())
            result['handrails']=staircase(b,im)
            for rail in result['handrails']:
                for name,(n,v) in rail.items():assert v==(0 if name=='gap' else n)
    print([d['ramp'] for d in result['current']],result['topology'],flush=True)
    save(dest,result)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
