"""Give the four west ramp posts and both rails their missing returns inside the far budget."""
from hav_entry import H
from return_map import *
from precision import overlap
def build(d,out):
    a=asset(d,H,2);assert len(a.t)==491
    # Shared plinth contact and caps underneath intersecting trim at the main door.
    seats=[];drop=[]
    for ids,host,ax in [([24,29],12,1),([216,217],198,2),([240,241],180,2),([297,298],180,2),
                        ([232,233],224,2),([338,339],330,2)]:
        t=a.tri[ids];n=normal(t)
        assert np.all(n[:,ax]>.999999)
        lo,hi=bounds(a.tri[a.groups[host]])
        assert np.all(t>lo-.00003)and np.all(t<hi+.00003)
        assert np.all(hi[ax]-t[:,:,ax]>.02)
        # Audit the particular roof/side of the covering host and cap footprint.
        h=a.groups[host]
        hull=a.tri[h[normal(a.tri[h])[:,ax]>.999999]]
        assert len(hull)==2
        axes=[i for i in range(3)if i!=ax]
        hullarea=sh.union_all(sh.polygons(hull[:,:,axes]))
        footprint=sh.union_all(sh.polygons(t[:,:,axes]))
        assert footprint.difference(hullarea.buffer(.00002)).area<1.e-9
        seats.append(dict(faces=ids,cover=host,area_m2=round(footprint.area,6),depth_mm=round(float(t[0,0,ax]-lo[ax])*1000,4)))
        drop+=ids
    keep=~np.isin(np.arange(len(a.t)),drop)
    tiles=Spare(a,a.q[keep],1024,5)
    T=[];Q=[];G=[]
    for g in (111,117,135,141,123,129):
        ids=a.groups[g];t=a.tri[ids];n=normal(t)
        assert len(t)==6
        post=g not in (123,129)
        for ax in ([1,0] if post else [1]):
            axes=[k for k in range(3)if k!=ax]
            src=ids[n[:,ax]<-.99999];assert len(src)==2
            u=a.tri[src].copy()
            if post:domain=uv_rect(u[:,:,axes])
            if not post:
                # Map the long edge of the sloping rail exactly from end to end.
                x=u[:,:,0];z=u[:,:,2]
                dz=z-(z[x>x.mean()].min()-z[x<x.mean()].min())*(x-x.min())/np.ptp(x)
                domain=uv_rect(np.stack([x,dz],axis=2))
            q=u[:,::-1].copy();q[:,:,ax]=t[:,:,ax].max()
            R=np.eye(3);R[ax,ax]=-1.
            sizes=[(5,32),(4,21),(4,15),(3,14)]if post else [(86,5),(55,4),(32,4),(21,3)]
            uv=slot(a,tiles,'ramp-%d-%d'%(g,ax),q,domain[:,::-1],src,domain,sizes,R)
            Q.extend(uv);T.extend(q);G.extend([g]*2)
    T,Q=np.array(T),np.array(Q)
    for typ in ('f4','f2'):
        s=overlap(np.vstack([a.q[keep],Q]).astype(typ).astype('f8'))
        assert not s['pairs_gt_1e_minus_9'],s
    rec=a.write(out/'edits',drop,T,Q,flat(T),sections=G,eps=1.e-8)
    mat=tiles.save(out/'edits')
    savej(out/'records'/H/'ramp.json',dict(recesses=seats,atlas=mat,export=rec))
    print(H,'rail',rec['after'],flush=True)
if __name__=='__main__':build(*map(P,sys.argv[1:3]))
