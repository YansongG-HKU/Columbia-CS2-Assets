from pathlib import Path as P
from precision import orient
import numpy as np,sys,json
from palette import sample
from PIL import Image
from uv_study import ROLES
def mask(q):
    return (abs(orient(q.astype('f4').astype('f8')))<=2e-9)|(abs(orient(q.astype('f2').astype('f8')))<=2e-9)
def survey(d):
    q=json.load(open(d/'precision.json'))
    return sorted(set(f.rsplit('/',1)[0] for f,ref in q.items()if ref['half_tiny'] or ref['tiny']))
def run(d,k):
    stem=json.load(open(d/'index.json'))[k]['base']
    q=np.concatenate([np.load(d/'cache'/k/(stem+t+'.fbx.npz'))['uv'].astype('f8')for t in ('','_LOD1')])
    u=np.unique(q[mask(q)],axis=0)
    wt=np.asarray([[i,j,6-i-j]for i in range(7)for j in range(7-i)],float)/6
    r=[]
    for tag in ROLES:
        a=np.asarray(Image.open(d/'staged'/k/(stem+'_'+tag+'.png')));S=len(a)
        ref=sample(a,(wt@u).reshape(-1,2),tag).reshape(len(u),-1,a.shape[-1])
        p=sample(a,(wt@u.astype('f2').astype('f8')).reshape(-1,2),tag).reshape(ref.shape)
        r.append(np.array([np.ptp(ref,axis=1).max(axis=1),abs(p-ref).max(axis=(1,2))]))
    a,b=np.max(r,axis=0);span=np.ptp(u,axis=1)*S
    print(k,len(u),S,np.round(span.max(0),3),'vary>1',sum(a>1),'max',round(max(a),2),'half',round(max(b),2),'gt3',sum(b>3),flush=True)
if __name__=='__main__':
    d=P(sys.argv[1])
    for k in survey(d):run(d,k)
