"""Index patches by common edges on a local horizontal plane. Merely touching at a vertex does not join two faces."""
from geo import *
from plane_clip import sign_ok,triangulate
import shapely as sh
def split(m,ids):
    # Connected triangles in one plane. Touching boxes may already share body vertices.
    t=m.tri[ids]
    separated=np.rint(t[:,:,:2]*1.e5).astype('i8')
    graph={};root=np.arange(len(t))
    def parent(a):
        while root[a]!=a:
            root[a]=root[root[a]];a=root[a]
        return int(a)
    for i,v in enumerate(separated):
        for edge in range(3):
            p=tuple(v[edge]);q=tuple(v[(edge+1)%3])
            if (q,p)in graph:
                a=parent(i);b=parent(graph[q,p])
                if a!=b:root[a]=b
            graph[p,q]=i
    by=defaultdict(list)
    for i,f in enumerate(ids):by[parent(i)].append(int(f))
    return list(by.values())
def capture(m,ignore=(),threshold=.015):
    t=m.tri;n=normal(t);omit=np.zeros(len(t),bool)
    omit[np.asarray(ignore,int)]=True
    flat=(abs(n[:,2])>.9999999)&(np.ptp(t[:,:,2],axis=1)<.000014)&~omit
    heights=t[:,:,2].mean(1)
    Z=np.rint(heights*1.e4).astype(int)
    XY=t[:,:,:2]
    weights=abs(np.linalg.det(XY[:,1:]-XY[:,:1]))*.5
    changed=[];out=[];qout=[];nout=[];keys=[];events=[];fails=[]
    for s in [-1,1]:
        on=np.flatnonzero(flat&(n[:,2]*s>.999))
        for z in np.unique(Z[on]):
            ids=on[Z[on]==z]
            if len(ids)<2 or weights[ids].sum()<threshold*2:continue
            regions=split(m,ids)
            if len(regions)<2:continue
            areas=[weights[I].sum()for I in regions]
            if max(areas)<threshold:continue
            rank=sorted(range(len(regions)),key=lambda i:(-areas[i],regions[i][0]))
            # Only compare nearby patches and never subtract an earlier rejected edit.
            kept=sh.Polygon()
            for j in rank:
                G=regions[j]
                if areas[j]<threshold:continue
                polys=sh.polygons(XY[G])
                own=sh.union_all(polys,grid_size=.0000001)
                if not kept.is_empty and (own&kept).area>threshold:
                    for f,x in zip(G,polys):
                        delta=sh.difference(x,kept,grid_size=.0000001)
                        lost=x.area-delta.area
                        if lost<.000005:continue
                        reason=None
                        if delta.area<min(.000002,x.area*.00001):delta=sh.Polygon()
                        delta=sh.simplify(delta,.0000005,preserve_topology=True)
                        T=triangulate(delta)
                        if len(T):
                            if s<0:T=T[:,::-1]
                            J=np.c_[XY[f],np.ones(3)]
                            W=np.dstack([T,np.ones((len(T),3))])@np.linalg.inv(J)
                            R=W@t[f];Q=W@m.q[f];N=W@m.n[f]
                            if W.min()<-.0001 or abs(Q-.5).max()>.5000005 or not sign_ok(Q) or np.min(normal(R)[:,2]*s)<.999999:
                                fails.append(dict(face=f,lost=float(lost)))
                                continue
                            out.extend(R);qout.extend(Q);nout.extend(N);keys.extend([int(G[0])]*len(T))
                        events.append(dict(face=f,z=round(float(heights[f]),6),sign=s,m2=round(float(lost),9),pieces=len(T)))
                        changed.append(f)
                kept=sh.union(kept,own,grid_size=.0000001)
    return changed,out,qout,np.asarray(nout).reshape(-1,3,3),keys,events,fails
