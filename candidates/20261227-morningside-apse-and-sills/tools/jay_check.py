"""Measure John Jay grade and the protected roof against the previous
Blender read of the complete FBX set. All stations in local metres."""
from pathlib import Path
import numpy as np,sys
from anchor_faces import fbx,j,save
from jay_return import controls,K
from guard8 import unsafe
from PIL import Image
from palette import sample
from uv_study import ROLES
from rays import samples4
def trace(mesh,xy,z):
    p=np.column_stack([xy,np.full(len(xy),z)])
    d=np.broadcast_to([0.,0.,-1.],p.shape)
    i,h,w=mesh.cast(p,d)
    assert np.min(i)>=0
    return z-h
def summarize(a):
    return np.r_[np.mean(a),np.quantile(a,[.5,.95,1])].round(6).tolist()
def validate(old,new):
    m,c,labels,boxes,st=controls(old)
    meshes=[fbx(new,K,l)[1] for l in range(3)]
    pre,b=fbx(old,K,2);post,f=fbx(new,K,2)
    assert len(b.t)==460 and len(f.t)==500 and not unsafe(f.uv).any()
    mask=(b.n[:,2]<-.99)&(abs(b.tri[:,:,2]).max(1)<.0001)
    assert mask.sum()==4 and (b.tri[mask,:,2].max()<.0001)
    assert np.array_equal(b.tri[~mask],f.tri[:-44])and np.array_equal(b.uv[~mask],f.uv[:-44])
    w0=j(old/'index.json')[K]['final'];w1=j(new/'index.json')[K]['final']
    for name,h in w0.items():
        if not (name==pre.name or name.startswith(pre.stem+'_')and name.endswith('.png')):assert h==w1[name],name
    png={}
    for role in ROLES:
        name=pre.stem+'_'+role+'.png'
        before=np.asarray(Image.open(pre.parent/name))
        after=np.asarray(Image.open(post.parent/name))
        assert before.shape==after.shape
        corners=np.vstack([np.eye(3),samples4()])
        uv=(corners@f.uv[:-44]).reshape(-1,2)
        dif=np.abs(sample(before,uv,role)-sample(after,uv,role))
        assert dif.max()==0.,(role,dif.max())
        png[role]=dict(old_surface_samples=len(uv),max_channel_delta=float(dif.max()),touched_pixels=int(np.any(before!=after,axis=2).sum()))
    W,Y,Z=st.T
    # Stay in the clear middle of the stair. Do not shoot through a door detail.
    YY=np.r_[Y[1:],-13.22];centers=.5*(Y+YY)
    x,y=np.meshgrid(np.linspace(-2.86,2.86,245),centers)
    a=np.column_stack([x.ravel(),y.ravel()])
    def levels(rows,z):
        return np.array([trace(v,rows,z)for v in [meshes[0],meshes[1],b,f]])
    z=levels(a,1.06)
    expected=np.repeat(Z,245)
    assert abs(z[[0,1,3]]-expected).max()<.00005
    y=np.linspace(Y[0]+.002,-13.235,411)
    a=np.stack([np.zeros_like(y),y],1)
    x=levels(a,1.035)
    assert abs(x[0]-x[1]).max()<.00005
    assert np.diff(x[3]).min()>-.00005
    edge={'centers':len(z[0]),'first_middle_last_and_intermediate_m':np.median(z.reshape(4,6,245),2).round(6).tolist(),
        'walking_line_n':len(a),'before_m':summarize(abs(x[0]-x[2])),'after_m':summarize(abs(x[0]-x[3]))}
    assert max(abs(x[0]-x[3]))<.081
    strips=[]
    for i in (6,8):
        X,Y0,_,U,V,h=boxes[i];A,B,_,D,E,H=boxes[i+1]
        xx,yy=np.meshgrid(np.linspace(X+.013,U-.013,473),np.linspace(Y0+.007,V-.007,41))
        xy=np.stack([xx.ravel(),yy.ravel()],1)
        select=((xy>[A,B])&(xy<[D,E])).all(1)
        levels_b=levels(xy,.125)
        delta=np.where(select,H,h)
        assert abs(levels_b[:2]-delta).max()<.00004
        assert abs(levels_b[3]-H).max()<.00004
        strips.append(dict(n=len(xy),inner_count=int(select.sum()),prior_delta_m=summarize(abs(levels_b[0]-levels_b[2])),
            new_delta_m=summarize(abs(levels_b[0]-levels_b[3]))))
    # Actual roof first hits over the hip, all dormers, and the rear projection.
    x,y=np.meshgrid(np.linspace(-31.95,31.95,650),np.linspace(-14.,14.85,300))
    xy=np.c_[x.ravel(),y.ravel()];oldz=trace(b,xy,51.);newz=trace(f,xy,51.)
    valid=(oldz>30)|(newz>30)
    assert np.max(abs(oldz[valid]-newz[valid]))<.0001
    return dict(asset=K,stairs=edge,planting=strips,high_roof_count=int(valid.sum()),roof_max_change_m=round(float(np.max(abs(oldz[valid]-newz[valid]))),7),
        maps=png,summary_fields=['mean','median','p95','max'],limit='No real-world validation of the stair level or claim of a five-arch entrance. Distant normals and projection checked offline.')
if __name__=='__main__':
    old,new,out=map(Path,sys.argv[1:4])
    q=validate(old,new)
    save(out/(K+'.json'),q)
    print(K,q['stairs'],q['high_roof_count'],q['roof_max_change_m'])
