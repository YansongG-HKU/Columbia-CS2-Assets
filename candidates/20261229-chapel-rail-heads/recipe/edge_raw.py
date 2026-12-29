"""Revisit the unmasked float32 counts with double-precision depth, alpha and a second pass that culls back faces."""
from chapel_fit import K
from layer_sweep import *
from ortho import raster
def explain(d):
    a=readmesh(d,K,2);alpha=texture_a(d,K,2)
    N=480
    hits=[];same=0
    for el in (.5,6,18,36,60,84):
        for az in np.arange(18)*20.:
            [p],s,o=project([(a.p,a.t)],az,el,N)
            q=axes(az,el)[:,2]
            z,i=raster(p,a.t,N)
            n=a.n@q
            raw=(i>=0)&(n[i]<-1.e-7)
            if not raw.any():continue
            z1,f=raster(p,a.t,N,1)
            r,j=cast(p,a,N,None)
            v,k=cast(p,a,N,alpha)
            w,b=cast(p,a,N,alpha,cull=1)
            for y,x in np.argwhere(raw):
                f0,f1,f2=[int(u[y,x])for u in (i,j,k)]
                same+=int(f0==f2)
                hits.append([int(az),float(el),int(x),int(y),f0,f1,f2,int(b[y,x]),bool(f2>=0 and n[f2]<-1.e-5 and w[y,x]<v[y,x]-.00002),
                    None if f[y,x]<0 else round(float(z[y,x]-z1[y,x])*1000,6)])
    return dict(count=len(hits),after_mask_active=sum(int(t[8])for t in hits),same_face_after_mask=same,
                columns=['az','el','x','y','unmasked32','unmasked64','masked64','masked64_front','active_after_mask','unmasked32_delta_mm'],values=hits)
if __name__=='__main__':
    for d in map(P,sys.argv[1:]):
        row=explain(d)
        print(d,row['count'],row['after_mask_active'],row['same_face_after_mask'],row['values'][:2])
