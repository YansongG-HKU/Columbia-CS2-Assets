"""Clip only the three partial over-door windows to the top of their actual L0 and L1 masonry occluders."""
from surface import Asset,normal
from avery_courses import K
from anchor_faces import fbx
from review import j,save
from components import components
import shutil,numpy as np,sys
from pathlib import Path
def cover(m,x,height):
    matches=[]
    for g in components(m.p,m.t,.0001):
        t=m.tri[g];a=t.min((0,1));b=t.max((0,1))
        if len(g)==12 and a[0]<x-1.428 and b[0]>x+1.428 and a[1]<-7.86512<b[1] and a[2]<2.761 and abs(b[2]-height)<.0001:
            assert np.max(abs(t-np.where(abs(t-a)<abs(t-b),a,b)))<.00007
            matches.append(g)
    assert len(matches)==1,(x,height,matches)
    return list(map(int,matches[0]))
def repair(src,batch,out):
    nm=j(src/'index.json')[K]['base'];dst=out/'edits'/K;dst.mkdir(parents=True)
    for f in (batch/'edits'/K).iterdir():
        if not f.name.endswith('_Win.fbx'):shutil.copyfile(f,dst/f.name)
    report=[];models=[fbx(src,K,l)[1]for l in [0,1]]
    for l in range(3):
        a=Asset(src/'staged',src/'cache',K,nm,l,'_Win')
        drop=[];T=[];Q=[];sectors=[];proof={}
        for key,x,h in [(63,-4.51,7.14),(83,.25,6.9972),(103,5.01,7.14)]:
            occluders=[cover(m,x,h)for m in models]
            g=a.group(key);t=a.tri[g]
            # One triangle of the rectangular opening was missing. Retain both curved spring points and all 15 arch faces.
            mask=t[:,:,2].min(1)<8
            assert len(g)==16 and sum(mask)==1
            u,b,c=t[mask][0]
            assert np.max(abs(np.array([u[0]-(x+1.428),b[2]-8.092,c[2]-8.092,c[0]-(x-1.428)])))<.00005
            k=(b[2]-h)/(b[2]-u[2]);R=b+(u-b)*k;L=c+(u-b)*k
            q=a.q[g];U,B,C=q[mask][0];r=B+(U-B)*k;s=C+(U-B)*k
            tt=np.stack([[R,b,c],[c,L,R]]);qq=np.stack([[r,B,C],[C,s,r]])
            assert (normal(tt)[:,1]<-.999).all()
            assert np.all(qq.min((0,1))>=q.min((0,1))-.00001) and np.all(qq.max((0,1))<=q.max((0,1))+.00001)
            T.append(np.concatenate([t[~mask],tt]));Q.append(np.concatenate([q[~mask],qq]))
            drop.extend(g);sectors.extend([key]*17)
            proof[str(key)]=dict(x=x,head_of_cover_m=h,opaque_boxes_by_tier=occluders)
        if l==0:reference=np.concatenate(Q)
        assert np.max(abs(reference-np.concatenate(Q)))<.000001
        rec=a.write(out/'edits',drop,np.concatenate(T),reference,sections=sectors)
        report.append(dict(anchors=proof,mesh=rec))
    save(out/'records'/(K+'-arch-windows.json'),report)
if __name__=='__main__':repair(*map(Path,sys.argv[1:]))
