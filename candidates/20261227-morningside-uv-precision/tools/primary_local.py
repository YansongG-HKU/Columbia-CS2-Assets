"""Minimize displacement at narrow UV edges before reserving extra atlas space.
The only admissible local transforms have a positive triangular Jacobian."""
from primary_shift import *
from pathlib import Path
def short_list(a,S,cap=20):
    h=a.astype('f2');n=len(a)
    lo=a.min(1);hi=a.max(1)
    options=[np.zeros_like(a)]
    for direction in [-1.,1.]:
        toward=np.nextafter(h,direction*np.float16(2.)).astype('f8')
        border=h.astype('f8')*.476+toward*.524
        delta=border-a
        for axis in [0,1]:
            x=a[:,:,axis];d=delta[:,:,axis]
            for i in range(3):
                for pivot in [None,lo[:,axis],hi[:,axis],(lo[:,axis]+hi[:,axis])*.5]:
                    v=np.zeros_like(a)
                    if pivot is None:v[:,:,axis]=d[:,i,None]
                    else:
                        den=x[:,i]-pivot
                        da=np.divide(d[:,i],den,out=np.zeros_like(den),where=abs(den)>1.e-12)
                        da[(da<-.981)|(da>16000)]=0.
                        v[:,:,axis]=(x-pivot[:,None])*da[:,None]
                    options.append(v)
            if axis==0:
                # U may shear along V without rotating the U tangent.
                for i in range(3):
                    for pivot in [lo[:,1],hi[:,1]]:
                        den=a[:,i,1]-pivot
                        da=np.divide(d[:,i],den,out=np.zeros_like(den),where=abs(den)>1.e-11)
                        v=np.zeros_like(a)
                        v[:,:,axis]=(a[:,:,1]-pivot[:,None])*da[:,None]
                        options.append(v)
    v=np.stack(options,axis=1)
    test=a[:,None,:,:]+v
    valid=(~unsafe(test.reshape(-1,3,2))).reshape(n,-1)
    valid&=np.sign(area2(test.reshape(-1,3,2))).reshape(n,-1)==np.sign(area2(a))[:,None]
    valid&=(test.min((2,3))>.0000001)&(test.max((2,3))<.9999999)
    dist=np.linalg.norm(v,axis=-1)*S
    valid&=dist.max(2)<1.55
    # Include the closest two-coordinate alternative whenever needed.
    old,ok=options2(a)
    test[:,0]=old;dist[:,0]=np.linalg.norm(old-a,axis=-1)*S;valid[:,0]=ok&(dist[:,0].max(1)<1.12)
    # Preserve tangent direction for nearly horizontal needle-thin
    # donors by expanding V round its own centre only.
    score=np.where(valid,dist.max(2)+dist.mean(2)*.35,np.inf)
    order=np.argsort(score,axis=1,kind='stable')[:,:cap]
    sel=np.arange(n)[:,None]
    return test[sel,order],valid[sel,order]
def solve2(root,dest,k,reference):
    raw=j(root/'index.json')[k]['base'];stem=root/'staged'/k/raw
    key=k.split('/')[1]
    with np.load(reference/(key+'.npz'))as data:
        a=data['orig'];v=data['v'];valid=data['valid'];S=int(data['S']);stats=data['stats']
    z=np.where((stats[:,:,0].max(1)>1.39)|(stats[:,:,2].max(1)>.30)|~valid)[0]
    C=[];idx=[];err=[]
    for l in range(0,len(z),800):
        subset=z[l:l+800]
        x,m=short_list(a[subset],S)
        i=np.where(m)[0]
        idx.extend(subset[i]);C.append(x[m])
    idx=np.array(idx,dtype=int)
    c=np.concatenate(C)
    samples=np.asarray([[i,j,3-i-j]for i in range(4)for j in range(4-i)],float)/3.
    h=np.zeros([len(c),len(ROLES),2])
    print(k,'probes',len(c),len(z),flush=True)
    for l,role in enumerate(ROLES):
        im=np.asarray(Image.open(stem.with_name(raw+'_'+role+'.png')))
        orig=sample(im,(samples@a).reshape(-1,2),role).reshape(len(a),-1)
        for i in range(0,len(c),7200):
            sl=slice(i,i+7200)
            after=sample(im,(samples@c[sl]).reshape(-1,2),role).reshape(len(c[sl]),-1)
            d=abs(after-orig[idx[sl]])
            h[sl,l]=np.c_[d.max(1),d.mean(1)]
    cost=h[:,:,0].max(1)+h[:,:,1].max(1)*3.+np.linalg.norm(c-a[idx],axis=-1).max(1)*S*.23
    ids=np.lexsort((cost,idx))
    best=ids[np.r_[True,np.diff(idx[ids])!=0]]
    sel=idx[best]
    v[sel]=c[best];valid[sel]=True
    stats=sampler(a,v,stem)
    risk=(stats[:,:,0].max(1)>2.2)|(stats[:,:,2].max(1)>.52)|~valid
    print(k,len(a),int(valid.sum()),int(risk.sum()),'shift px',np.percentile(np.linalg.norm((v-a)*S,axis=-1).max(1),[0,50,95,100]).round(4),'transfer',np.percentile(stats[:,:,0].max(1),[50,90,95,99,100]).round(2),flush=True)
    np.savez_compressed(dest/(key+'.npz'),v=v,valid=valid,stats=stats,orig=a,risk=risk,S=S)
options2=options
if __name__=='__main__':
    root,dest,ref=map(Path,sys.argv[1:4]);dest.mkdir(exist_ok=True)
    for k in sys.argv[4:]:solve2(root,dest,k,ref)
