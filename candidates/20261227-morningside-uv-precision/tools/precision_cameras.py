"""Select identical camera positions which see changed faces, prior to shading."""
from review import j,save
from anchor_faces import fbx
from pathlib import Path
import numpy as np,sys
from ortho import axes,project,raster
from scipy.ndimage import uniform_filter
def select(before,after,k,close):
    src=fbx(before,k,0)[1];dst=fbx(after,k,0)[1]
    assert np.array_equal(src.tri,dst.tri)
    moved=(src.uv!=dst.uv).any((1,2))
    raw=[(src.p,src.t)]
    total=[fbx(before,k,l)[1].p for l in range(3)]
    for role in ('_Win','_Gls'):
        try:m=fbx(before,k,0,role)[1]
        except FileNotFoundError:continue
        raw.append((m.p,m.t));total.append(m.p)
    N=464;top=0;peak=0;detail=None
    for az in range(18,360,36):
        for el in (13,28):
            M=axes(az,el)
            screen,pitch,corner=project(raw,az,el,N)
            z,idx=raster(screen[0],src.t,N)
            for v,(p,t)in zip(screen[1:],raw[1:]):
                d,j=raster(v,t,N);idx[d>z+.0002]=-1
            live=(idx!=-1)&moved[idx]
            score=(live.sum()+.091*(idx>=0).sum())*pitch**1.35
            if score>top:
                top=score
                vert=np.vstack(total)@M
                lo,hi=vert.min(0),vert.max(0)
                main=dict(center=(((lo+hi)*.5)@M.T).round(6).tolist(),eye=M[:,2].round(8).tolist(),
                    scale=round(max(hi[:2]-lo[:2])*1.123,5),size=672,frames=['old0','new0','old1','new1','old2','new2'])
            if close and live.any():
                w=int(np.clip(12/pitch,40,100))
                fill=uniform_filter(live.astype(float),w)
                if fill.max()>peak:
                    peak=float(fill.max())
                    y,x=np.unravel_index(fill.argmax(),fill.shape)
                    target=[*(corner+([x+.5,y+.5]*np.array(pitch))),np.median(z[live])]
                    detail=dict(center=(M@target).round(5).tolist(),eye=M[:,2].round(8).tolist(),
                                 scale=round(w*pitch*1.42,5),size=670,frames=['old0','new0','old1','new1'])
    info=dict(main=main)
    if close and detail:info['surface']=detail
    print(k,int(moved.sum()),round(peak,3),flush=True)
    return info
if __name__=='__main__':
    old,new,out=map(Path,sys.argv[1:4])
    cfg={k:select(old,new,k,k.split('/')[1]in sys.argv[4:])for k in sorted(j(new/'index.json'))}
    save(out,cfg)
