"""Repeat alpha-aware body culling on an alternate raster. Retain every raw hit and probe its projected neighbourhood."""
from layer_sweep import *
def zone(d,k,N,m,angles=(.213,1.18,3.11,7.87,12.44,26.93,39.17,54.94,72.013,84.76,89.44),level=2,check=True):
    a=readmesh(d,k,level);alpha=texture_a(d,k,level)
    geoms=[(b.p,b.t)for t in TAGS if (b:=readmesh(d,k,level,t))is not None]
    hits=0;raw=0;bands=Counter();sets=Counter();through=0;fronts=0;examples=[]
    for el in angles:
        for az in np.arange(m)*(360./m):
            ps,step,o=project(geoms,az,el,N)
            q=axes(az,el)[:,2]
            z,i=cast(ps[0],a,N,alpha)
            live=i>=0
            n=a.n@q
            back=live&(n[i]<-1.e-5)
            hits+=int(live.sum())
            if not back.any():continue
            b,h=cast(ps[0],a,N,alpha,cull=1)
            raw+=int(back.sum())
            active=back&(b<z-.00002)
            fronts+=int(active.sum())
            through+=int(np.sum(back&(h<0)))
            sets.update(map(int,i[active]))
            if not check:continue
            for y,x in np.argwhere(active):
                f=int(i[y,x]);obs='larger'
                t=ps[0][a.t[f],:2]
                s=np.linalg.solve(np.c_[t,np.ones(3)].T,[x+.5,y+.5,1.])
                p=s@a.tri[f]
                # Offset the ray on screen without changing direction. Does a
                # back still occur at every neighbour? Include the eight axes.
                for um in (5,25,50,100,250,500,1000,2000,5000,10000):
                    pts=ps[0].copy();pts[:,:2]=(pts[:,:2]-[x+.5,y+.5])*(step*1.e6/um)+1.5
                    r,j=cast(pts,a,3,alpha)
                    if ((j<0)|(n[j]>=-1.e-5)).any():
                        obs=str(um);break
                bands[obs]+=1
                if len(examples)<8 or obs=='larger':
                    examples.append([f,round(float(az),5),float(el),int(x),int(y),np.round(p,7).tolist(),obs])
    return dict(resolution=N,views=m*len(angles),hits=hits,raw=raw,visible_body=fronts,through=through,
                faces=sorted(sets.items()),edge_zone_per_axis_um=dict(bands),examples=examples)
if __name__=='__main__':
    d=P(sys.argv[1]);k=sys.argv[2]
    for m,n in [(29,508),(31,917)]:
        r=zone(d,k,n,m,check=len(sys.argv)<4)
        print(r,flush=True)
