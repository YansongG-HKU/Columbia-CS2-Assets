"""Preserve the Pupin entrance, its six steps and the two roof stations."""
from shell_parts import *
from window_match import data,support
from review import j,save
from pathlib import Path
from rays import Mesh
import sys
K='Columbia/PupinHall'
def tower(cyl,cap):
    a,b=cyl[0],cap[0];center=(b.min(0)+b.max(0))[:2]/2
    radius=np.linalg.norm(a[:,:2]-center,axis=1).max()
    z=a[:,2].min();height=b[:,2].min()
    # 8-sided base and a 12-sided outer ring use the same XY extrema.
    # The soffit between these is a real overhang, with no overlapping end caps.
    ns=[ring(center,radius,z,8),ring(center,radius,height,8)]
    for n,i in [(12,0),(10,3),(8,5)]:
        h=np.unique(b[:,2].round(4))[i]
        layer=b[abs(b[:,2]-h)<.00007]
        r=np.median(np.linalg.norm(layer[:,:2]-center,axis=1))
        ns.append(ring(center,r,layer[:,2].mean(),n))
    ns.append(np.array([[*center,b[:,2].max()]]))
    geo=drum(ns,center)
    assert not any(topology(*geo).values())
    return geo
def make(root,out):
    row=j(root/'index.json')[K]
    old,w=data(root/'cache',K,row['base'],2)
    d=pieces((old.p,old.t))
    v=d[6][0]
    # Three volumes at two shared edges become one concave outline.
    main=prism(v[[0,4,22,18,16,12,14,10],:2],v[:,2].min(),v[:,2].max())
    a=d[764][0]
    cornice=prism(a[24:32,:2][::-1],a[:,2].min(),a[:,2].max())
    parts=[d[0],main,d[48],d[60],tower(d[72],d[116]),tower(d[306],d[350]),cornice]
    # Keep all the original tread, jamb, lintel, cap and pedestal triangles.
    parts+=[d[k] for k in sorted(d) if 540<=k<764]
    g=combine(parts)
    print([len(t)for _,t in parts],len(g[1]),topology(*g),support(w,Mesh(*g)))
    assert len(g[1])<=500 and not any(topology(*g).values())
    write_geo(g,out/(K+'.npz'))
if __name__=='__main__':make(*map(Path,sys.argv[1:]))
