"""Transfer the same visible opening and UV coordinates to all three ranks."""
from low_glass import layer,K,normal,soup,group,P,np,desc,bounds,Counter,asset,readmesh,Wgrid,classify
from low_rect import orient,facets,sh
from edge_class import impacts,edge_score
def frames(w):
    result={}
    for k,s in sorted(w.groups.items()):
        n=normal(w.tri[s])[0].round(5);n/=np.linalg.norm(n)
        b=np.array([-n[1],n[0],0.])
        U=np.stack([b,[0.,0.,1.]],axis=1)
        xyz=w.tri[s].reshape(-1,3)
        u=xyz@U
        q=w.q[s].reshape(-1,2)
        mat=np.linalg.lstsq(np.c_[u,np.ones(len(u))],q,rcond=None)[0]
        error=abs(u@mat[:2]+mat[2]-q).max()
        assert error<1.e-6 and np.ptp(xyz@n)<1.e-5 and (orient(u.reshape(-1,3,2))>0).all()
        shape=sh.union_all(sh.polygons(u.reshape(-1,3,2)))
        assert shape.is_valid and shape.geom_type=='Polygon'
        result[k]=(s,n,U,u,mat,shape,float((xyz@n).mean()))
    return result
def mask(k,a,n,U,plane,r):
    ob=[]
    # The diagonal faces of the octagonal drum are already unobstructed.
    if k in [61,63,65,67]:
        for z in range(16879,16975,12):
            t=a.tri[a.groups[z]].reshape(-1,3)
            if (t@n).max()<plane or (t@n).min()>plane:continue
            poly=sh.MultiPoint(t[:,:2]).convex_hull
            line=sh.LineString((np.array([plane*n+50.*U[:,0],plane*n-50.*U[:,0]]))[:,:2])
            seg=poly&line
            if seg.is_empty:continue
            u=sh.get_coordinates(seg)@U[:2,0]
            ob.append(sh.box(u.min(),t[:,2].min(),u.max(),t[:,2].max()))
        assert len(ob)==2
    elif k<=60:
        for z in (64,70,2802,2808,4231,4255,14447,14573):
            t=a.tri[a.groups[z]].reshape(-1,3)
            if (t@n).max()<plane or (t@n).min()>plane:continue
            u=t@U
            box=sh.box(*u.min(0),*u.max(0))
            if z==4255:
                # Only the side legs of this U profile reach the return windows.
                if k not in (42,50):continue
                sign=1. if k==50 else -1.
                x,y=sorted([sign*16.9,sign*17.95])
                box=sh.box(x,16.8,y,19.6)
            ob.append(box)
        if k in (10,12,23,25,36,38):
            # The transverse returns are behind the cornice all the way to the head.
            who=87 if k<30 else 2826
            u=a.tri[a.groups[who]].reshape(-1,3)@U
            assert abs(u[:,1].min()-16.8)<.0001
            ob.append(sh.box(*u.min(0),*u.max(0)))
    return sh.union_all(ob).buffer(r,join_style='mitre') if len(ob)else sh.Polygon()
def windows(d,adj=.012,eps=.00045,curve=.0004):
    a=asset(d,K,0);w=layer(d,0)
    new=[];q=[];source=[];tiers=[];lost={}
    for k,(s,n,U,u,mat,base,p)in frames(w).items():
        plane=p-.03+adj
        cap=mask(k,a,n,U,plane,eps)
        opening=base if cap.is_empty else base-cap
        if len(s)>2:
            # Keep the first surviving vertex of each half-circle for the corner return.
            lower,upper=opening.bounds[0],opening.bounds[2]
            A=np.sort(u[:,0])
            v=A[A>lower+.0001].min()
            w0=A[A<upper-.0001].max()
            assert abs(v-lower)<.015 and abs(w0-upper)<.015
            opening=opening.intersection(sh.box(v,20.,w0,32.)).simplify(.00001).buffer(-curve,join_style='mitre')
        elif k in (0,4,8,14,20,66,68):
            opening=opening.buffer(-.00044,join_style='mitre')
        if base.area-opening.area>1.e-7:
            assert opening.area>base.area*.28,(k,base.area,opening.area)
            tri=facets(opening)
            # The original tessellation includes points along the spring line.
            rev=orient(tri)<0.;tri[rev]=tri[rev,::-1]
            u2=tri@mat[:2]+mat[2]
            lost[int(k)]=dict(area_m2=base.area,occluded_m2=base.area-opening.area,fragments=len(sh.get_parts(opening)),faces=len(tri))
        else:
            tri=u.reshape(-1,3,2);u2=w.q[s]
        y=tri@U.T
        q.append(u2);source.extend([int(k)]*len(tri))
        new.append(y+plane*n)
        tiers.append(y+(p-.03+.018+(.5 if k>60 else 0))*n)
    return np.vstack(new),np.vstack(tiers),np.vstack(q),np.array(source),lost
