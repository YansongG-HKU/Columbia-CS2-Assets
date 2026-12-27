"""Collect actual texture precision outliers for local, shared correction."""
from uv_fidelity import *
from review import j
def cases(before,after,k):
    issues=[]
    for f,v in j(after/'fidelity'/(k+'.json'))['maps'].items():
        e=v.get('changed',dict(maximum=0))
        if e['maximum']>1.0001:issues.append((f,f.split('_')[-1][:-4]))
    if not issues:return
    a,b=[],[]
    for i in [0,1]:
        p=fbx(before,k,i)[1];q=fbx(after,k,i)[1]
        flags=np.any(p.uv!=q.uv,axis=(1,2))
        a.extend(p.uv[flags]);b.extend(q.uv[flags])
    orig=np.stack(a);remap=np.stack(b)
    Q,ind=np.unique(orig,axis=0,return_index=True)
    T=remap[ind]
    w=np.array([[i,j,3-i-j]for i in range(4)for j in range(4-i)])/3.
    A=(w@Q).reshape(-1,2);B=(w@T).reshape(-1,2)
    error=np.zeros(len(T))
    for f,r in issues:
        _,a=load(before/'staged'/k/f);_,b=load(after/'staged'/k/f)
        S=a.shape[0]
        e=abs(sample(a,A,r)-sample(b,B,r)).reshape(len(T),-1).max(1)
        error=np.maximum(error,e)
    slots=np.flatnonzero(error>2.0);x=np.argmax(error)
    print(k,len(slots),int(sum(error>3)),round(float(error.max()),2),'max donor',round(float(np.max(np.ptp(Q[slots],axis=1))*S),2)if len(slots)else None,
          'orig',np.round(Q[x]*S,3).tolist(),'new',np.round(T[x]*S,3).tolist(),flush=True)
    np.savez_compressed('check27/'+k.split('/')[1]+'.npz',Q=Q,T=T,idx=ind,delta=error)
if __name__=='__main__':
    before,after=map(Path,sys.argv[1:3])
    for k in j(after/'index.json'):cases(before,after,k)
