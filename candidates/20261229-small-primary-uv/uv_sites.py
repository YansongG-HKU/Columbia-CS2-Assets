import numpy as np,json,sys
from pathlib import Path as P
from sample_uv import mask,survey
from uv_study import footprint,ROLES
from fbx_helpers import *
from PIL import Image
def read(p):return json.loads(p.read_text())
def gather(d,k):
    e=read(d/'index.json')[k]
    folder=d/'staged'/k;stem=e['base'];g=[]
    for suf in ('','_LOD1'):
        f=folder/(stem+suf+'.fbx');t,v=parse_fbx.parse(str(f));b=node(t,'Objects/Geometry')
        q=map_uv(b)
        g.append((f,t,v,b,q))
    u=np.concatenate([s[4]for s in g])
    S=Image.open(folder/(stem+'_BaseColor.png')).width
    shared=read(folder/'settings.json')['sharedAssets'];assert all(shared[stem+'_LOD1_'+r+'.png']==stem+'_'+r+'.png'for r in ROLES)
    return folder,stem,g,u,S
def free(alluv,S,pad):
    return footprint(np.r_[alluv.astype('f4').astype('f8'),alluv.astype('f2').astype('f8')],S,4,pad)
def available(m,d):
    h=d//4
    p=np.pad(m.cumsum(0).cumsum(1),((1,0),(1,0)))
    y,x=np.where((p[h:,h:]-p[h:,:-h]-p[:-h,h:]+p[:-h,:-h])==0)
    return np.c_[x,y]
if __name__=='__main__':
 d=P(sys.argv[1])
 for k in survey(d):
    folder,stem,g,u,S=gather(d,k)
    old,inv=np.unique(u[mask(u)],axis=0,return_inverse=True)
    used=free(u,S,9)
    print(k,len(old),S,[(t,int(np.sum((available(used,t)*4+t<=1024).all(1))),len(available(used,t)))for t in (32,64,96)],np.round(np.ptp(old,axis=1).max(0)*S,4),flush=True)
