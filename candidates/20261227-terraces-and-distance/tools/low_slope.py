import numpy as np
import shapely
from shell_parts import *
def cap(outline,flag=0):
    # Use the measured LOD1 inner boundaries. The near roof's central partition
    # is obscured by the drum, so no additional cuts are needed in that region.
    rings=[
        [-28.65,-5.4,-17.1,23.3],[17.1,-5.3,28.65,23.4],
        [-16.3,-15.4,16.4,-6.1],[-14.4,24.1,14.3,37.65]]
    holes=[];data={tuple(a[:2]):a[2] for a in outline}
    for a,b,c,d in rings:
        r=np.array([[a,b],[c,b],[c,d],[a,d]])
        for x,y in r:
            data[x,y]=22.85
        holes.append(r)
    poly=shapely.Polygon(outline[:,:2],holes)
    f=[]
    for g in [poly]+[shapely.Polygon(p) for p in holes]:
        q=shapely.constrained_delaunay_triangles(g)
        for t in shapely.get_parts(q):
            xy=shapely.get_coordinates(t)[:3,:2]
            coords=np.c_[xy,[data[tuple(p)] for p in xy]]
            if normal(coords[None])[0,2]<0:coords=coords[::-1]
            f.append(coords)
    return tris([np.array(f)])
def rebuilt(outline):
    # Four separate LOD1 perimeter terraces, with radial partitions starting at
    # LOD1 re-entrant corners instead of a single flat cruciform roof slab.
    a=outline
    ends=[(0,1,2,11),(2,3,4,5),(8,5,6,7),(10,11,8,9)]
    low=[
        [-16.3,-15.4,16.4,-6.1],[17.1,-5.3,28.65,23.4],
        [-14.4,24.1,14.3,37.65],[-28.65,-5.4,-17.1,23.3]]
    pieces=[]
    for indices,(x,y,r,t) in zip(ends,low):
        ext=a[list(indices)]
        base=footprint_ring([[x,y],[r,y],[r,t],[x,t]],22.85)
        pieces.extend([panels(ext,base),fill_ring(base)])
    core=a[[11,2,5,8]]
    base=footprint_ring([[-16.3,-5.4],[16.4,-5.3],[14.3,23.4],[-14.4,23.3]],22.85)
    pieces.extend([panels(core,base),fill_ring(base)])
    return tris(pieces)
