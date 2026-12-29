from geo import *
from stone_joints import E
from PIL import Image
from reveal_study import loose
import shapely as sh
def occupied(d):
    layers=[readmesh(d,E,i)for i in [0,1]]
    uv=np.vstack([m.uv for m in layers])
    return sh.STRtree(sh.polygons(uv))
def vacancies(d,S=24):
    tree=occupied(d)
    lo=np.arange(0,4096-S+1,S)
    x,y=np.meshgrid(lo,lo)
    origins=np.c_[x.ravel(),y.ravel()]
    boxes=sh.box(x.ravel()/4096,y.ravel()/4096,(x.ravel()+S)/4096,(y.ravel()+S)/4096)
    used,_=tree.query(boxes,predicate='intersects')
    return origins[np.setdiff1d(np.arange(len(x.ravel())),np.unique(used))]
if __name__=='__main__':
 d=P('v210')
 for pitch in [40,32,24,20]:
    pts=vacancies(d,pitch);print('free',pitch,len(pts))
    if len(pts)<220:continue
    x,y=pts.T
    for f in sorted((d/'staged'/E).glob('*.png')):
        if 'LOD2'in f.stem:continue
        root=np.asarray(Image.open(f))
        c=root[4095-y-pitch//2,x+pitch//2];print(f.name,Counter(map(tuple,c.astype(int).tolist())).most_common(2))
    break
 m=readmesh(d,E,0);sel=loose(m)[0]
 p=m.tri[~sel];a=np.round(p*1e5).astype('i8')
 e=Counter(tuple(sorted((tuple(p[i]),tuple(p[(i+1)%3]))))for p in a for i in range(3))
 print(Counter(e.values()))
