"""Where the intermediate mesh folds a thin member into a tetrahedral section,
compare its interpolated normals with the adjoining levels in identical views."""
from surface import *
from anchor_faces import fbx
from rays import Mesh
from review import j,save
from ortho import project,axes,raster
import sys
K='Columbia/LewisohnHall'
def split(m,n):
    d=np.sum(m.n[:,None,:]*n,2)
    mask=(d<.03).any(1)
    x=n.copy();x[mask]=m.n[mask,None]
    return mask,x
def angular(na,nb):
    C=np.clip(np.sum(na*nb,1),-1.,1.)
    light=np.array([[x,y,z]for x in (1.,0.,-1.)for y in (-1.,0.,1.)for z in (.27,1.3)if x or y])
    light=norm(light)
    value=np.abs(np.maximum(na@light.T,0.)-np.maximum(nb@light.T,0.)).mean(1)
    return np.stack([np.arccos(C)*180/np.pi,value],1)
def data(root,k,l):
    f,m=fbx(root,k,l);q=np.load(root/'cache'/k/(f.name+'.npz'))
    return m,q['n'].astype('f8')
def unit0(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-12)
def audit(root,k=K,new=None,N=818):
    models=[data(root,k,l)for l in range(3)]
    m,n=models[1];mask,flat=split(m,n)
    if new is not None:
        updated,flat=data(new,k,1)
        assert np.array_equal(updated.tri,m.tri)and np.array_equal(updated.uv,m.uv)
    gg=[]
    for l in range(3):
        t=[]
        for name in ['_Win','_Gls']:
            try:t.append(fbx(root,k,l,name)[1])
            except FileNotFoundError:pass
        gg.append(t)
    records=[];sums=np.zeros((2,5))
    vis=np.zeros(len(m.t),float)
    for az in range(0,360,30):
        for el in (5,24,47):
            screen,step,lo=project([(m.p,m.t)],az,el,N)
            R=axes(az,el);axis=R[:,2]
            D,F=raster(screen[0],m.t,N);y,x=np.where((F>=0)&mask[F])
            if not len(y):continue
            source=np.column_stack([lo[0]+(x+.5)*step,lo[1]+(y+.5)*step,np.full(len(x),screen[0][:,2].max()+4.)])@R.T
            V=-np.broadcast_to(axis,source.shape)
            h,d,w=m.cast(source,V)
            ok=(h>=0)&mask[h]&((m.n[h]@axis)>.02)
            for surf in gg[1]:ok&=surf.cast(source,V)[1]>d-.00005
            fill=np.flatnonzero(ok)
            np.add.at(vis,h[ok],step*step)
            if not len(fill):continue
            nold=unit0(np.einsum('ij,ijk->ik',w[ok],n[h[ok]]))
            nnew=unit0(np.einsum('ij,ijk->ik',w[ok],flat[h[ok]]))
            record=dict(az=az,el=el,area_m2=round(len(fill)*step*step,5))
            for a,l in enumerate([0,2]):
                ref,field0=models[l]
                idx,z,lam=ref.cast(source[ok],V[ok])
                v=(idx>=0)&(abs(z-d[ok])<.25)&((ref.n[idx]@axis)>.02)
                for g in gg[l]:v&=g.cast(source[ok],V[ok])[1]>z-.00005
                target=unit0(np.einsum('ij,ijk->ik',lam[v],field0[idx[v]]))
                r=np.r_[v.sum(),angular(nold[v],target).sum(0),angular(nnew[v],target).sum(0)]*step*step
                sums[a]+=r;record[l]=r.round(6).tolist()
            records.append(record)
    report=dict(near_and_far=[dict(overlap_m2=round(s[0]/36,6),angle_before=round(s[1]/s[0],6),
          angle_after=round(s[3]/s[0],6),diffuse_before=round(s[2]/s[0],6),diffuse_after=round(s[4]/s[0],6))for s in sums],
         geometric_area_m2=round(m.area[mask].sum(),6),avg_visible_m2=round(vis.sum()/36,6),
         visible_faces=int((vis>0).sum()),total=int(mask.sum()),views=records)
    print({k:v for k,v in report.items()if k!='views'},flush=True)
    return report
if __name__=='__main__':
    old,out=map(Path,sys.argv[1:3])
    new=Path(sys.argv[3])if len(sys.argv)>3 else None
    save(out,audit(old,new=new))
