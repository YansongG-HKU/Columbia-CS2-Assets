"""Screen CPU samples in the assigned base colour. Missing centres on tiny faces and black pixels are diagnostics, not material errors."""
from pathlib import Path
import numpy as np,sys,re,json
from chart import area2
from review import j,save
from PIL import Image
from ortho import raster
def one(src,k,row,l):
    name=row['base']+['','_LOD1','_LOD2'][l]
    loc=src/'staged'/k
    ref=name+'_BaseColor.png'
    shared=j(loc/'settings.json').get('sharedAssets',{})
    cold=loc/shared.get(ref,ref)
    if not cold.exists() and l==1 and ref not in shared:cold=loc/(row['base']+'_BaseColor.png')
    if not cold.exists():return dict(missing=ref)
    with np.load(src/'cache'/k/(name+'.fbx.npz')) as data:
        q=data['uv'].astype('f8');p=data['p'][data['t']].astype('f8')
    ar=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5
    if q.size==0:return dict(missing='uv')
    vals=np.asarray(Image.open(cold).convert('RGB'));h,w=vals.shape[:2]
    u,v=np.floor((q.mean(1)%1.)*[w,h]).astype(int).T
    dark=vals[h-1-v,u].max(1)==0
    def check(mask):
        return [int(np.sum(mask)),round(float(ar[mask].sum()),5),round(float(ar[mask].max(initial=0)),5)]
    half=area2(q.astype('f2').astype('f8'))
    pre=area2(q)
    data=dict(file=cold.name,res=[w,h],triangles=len(q),area_m2=round(float(ar.sum()),4),
         black=check(dark),zero=check(pre==0),half_zero=check(half==0),half_flip=check(half*pre<0),sub_texel=check(abs(pre)*(w*h/2)<1.))
    return data
def run(src,out,rx='.'):
    for k,row in sorted(j(src/'index.json').items()):
        if not re.search(rx,k):continue
        path=out/(k+'.json')
        if not path.exists():save(path,[one(src,k,row,l) for l in range(3)])
        t=j(path)
        if any('missing' in a for a in t):print(k,[a.get('missing')for a in t],flush=True)
        else:print(k,*[round(a[key][1],3) for key in ['black','zero','half_zero','half_flip','sub_texel']for a in t],flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:3]),*sys.argv[3:])
