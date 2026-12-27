"""Low Memorial Library LOD2. Keep exported stair slopes, plinth, pediment, ten tapered supports and 4 corner setbacks."""
from pathlib import Path
import sys
from arch_fit import Inspector,load_meshes
from review import save,j
from shell_parts import *
from dome import K

def lowplan():
    coord=[[-17,-16],[17,-16],[17,-6],[29.25,-6],[29.25,24],[15,24],
        [15,38.25],[-15,38.25],[-15,24],[-29.25,24],[-29.25,-6],[-17,-6]]
    items=[prism(coord,2.385,22.85)]
    for x in (-1,1):
        for bounds in [[15,24,30.5],[17,-12.5,-6]]:
            w,y,r=bounds
            a,b=sorted([w*x,21.5*x])
            items.append(box([a,y,2.385],[b,r,19.6]))
    return boolean(items)
def columns(d):
    G=[]
    for k in (29,30,31,34,35,37,64,72,80,88):
        v=d[k][0]
        rings=[]
        for h in (6.06,16.8):
            q=v[abs(v[:,2]-h)<.0001]
            c=q.mean(0);w,l=np.ptp(q[:,:2],axis=0)/2
            x,y,_=c
            rings.append(footprint_ring([[x-w,y-l*.75],[x+w,y-l*.75],[x+w,y+l*.75],[x-w,y+l*.75]],h))
        G.append(solid(rings))
    return G
def crown(d,n=(16,16,16,12,6,6),profile=None):
    center=[0,9]
    raw=d[144][0]
    mask=abs(raw[:,2]-19.6)<.001
    a=raw[mask,:2]
    a=a[np.argsort(np.arctan2(a[:,1]-9,a[:,0]))]
    rings=[footprint_ring(a,z) for z in (19.6,30.10)]
    rings.append(footprint_ring((a-center)*16.35/16+center,32.60))
    if profile is None:profile=[(13.927,33.8),(11.832,37.48),(9.113,39.8703),(5.912,41.5687),(2.7,41.8),(2.6,42.9)]
    for (r,z),nseg in zip(profile,n,strict=True):
        # Compensate chord sag in polygon approximation of the radial reference.
        u=r*np.cos(np.pi/(2*nseg))/np.cos(np.pi/nseg)
        rings.append(ring(center,u,z,nseg))
    rings.append(np.array([[0.,9.,43.57]]))
    return drum(rings,center)
def main(root,out):
    row=j(root/'index.json')[K]
    cur,mid=[load_meshes(root/'cache',K,row,l) for l in (2,1)]
    grade=Inspector(cur,mid,320)
    d=pieces(cur[''])
    items=[d[i] for i in (0,11,22,28,49)]+columns(d)+[lowplan()]
    print('base',sum(len(q[1]) for q in items),len(items[-1][1]))
    m=combine(items+[crown(d)])
    print(len(m[1]),topology(*m),grade.test(m))
    write_geo(m,out/(K+'.npz'))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
