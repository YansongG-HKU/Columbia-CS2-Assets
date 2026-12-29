"""Give the long, straight mullion seams the exact opposing control stations too."""
from low_tiles import *
from low_parts import soup,clusters
def segments(t,q,i,j,p):
    a=t[i];z=a[(j+1)%3]-a[j]
    ws=(p-a[j])@z/(z@z)
    good=((ws>1.e-6)&(ws<1.-1.e-6)&(np.linalg.norm(a[j]+z*ws[:,None]-p,axis=1)<.00000001))
    return np.unique(ws[good])
def adjust(values,main):
    if values[0]>values[-1]:return adjust(values[::-1],main)[::-1]
    lo,hi=np.array(values[[0,-1]],dtype='f2').view('u2').astype('i4')
    centres=np.arange(lo,hi+1).astype('u2').view('f2').astype('f8')
    assert len(centres)>=len(values)
    a=centres.astype('f2')
    below=np.nextafter(a,np.float16(0.)).astype('f8')
    above=np.nextafter(a,np.float16(1.)).astype('f8')
    low=(below+centres)*.5+2.e-7
    high=(above+centres)*.5-2.e-7
    pos=np.clip(values[:,None],low,high)
    cost=(pos-values[:,None])**2
    # Dynamic programming over representable coordinates, endpoints pinned.
    prev=np.full(len(centres),np.inf);prev[0]=0.
    trace=[]
    for e in cost[1:]:
        c=prev[None,:]+np.where(np.tri(len(e),k=-1)>0,0.,np.inf)
        trace.append(c.argmin(1))
        prev=e+c.min(1)
    assert np.isfinite(prev[-1])
    order=[len(prev)-1]
    for w in reversed(trace):order.insert(0,int(w[order[0]]))
    result=pos[np.arange(len(order)),order]
    result[[0,-1]]=values[[0,-1]]
    for precision in ['f4','f2']:assert np.all(np.diff(result.astype(precision).astype('f8'))>0.)
    return result
def split(x,q,n,g,l,verbose=False):
    candidates=np.where((abs(x[:,:,0].mean(1))>14.95)&(abs(x[:,:,0].mean(1))<15.8)&(np.ptp(x[:,:,0],axis=1)<.0000001))[0]
    hit=[]
    for i in candidates:
        if not ((np.max(abs(x[i,:,1]-34.165))<.081 and np.ptp(x[i,:,2])>=4.59 and abs(x[i,:,2].min()-7.86)<1.e-5)or
          (np.ptp(x[i,:,1])>11.59 and np.max(abs(x[i,:,2]-26.82))<.121)):continue
        hit.append(i)
    areas=[];new=[];tex=[];ns=[];owners=[];drop=[]
    for i in hit:
        col=x[i,:,0].mean()
        cand=candidates[abs(x[candidates,:,0].mean(1)-col)<.00000001]
        p=np.unique(x[cand].reshape(-1,3),axis=0)
        rows=0
        for j in range(3):
            v=segments(x,q,i,j,p)
            if not len(v):continue
            A=x[i,j];B=x[i,(j+1)%3]
            if not ((abs(A[1]-34.165)<.000001 and abs(B[1]-34.165)<.000001)
                or (abs(A[2]-26.82)<.000001 and abs(B[2]-26.82)<.000001)):continue
            rows+=1
            w=np.r_[0.,v,1.]
            b=np.zeros((len(w)-1,3,3))
            b[:,0,j]=1.-w[:-1];b[:,0,(j+1)%3]=w[:-1]
            b[:,1,j]=1.-w[1:];b[:,1,(j+1)%3]=w[1:]
            b[:,2,(j+2)%3]=1.
            tri=b@x[i];uv=b@q[i]
            old=uv.copy()
            if np.any(affected(uv)):
                a0=q[i,j];b0=q[i,(j+1)%3]
                main=int(np.argmax(abs(a0-b0)))
                u=(1.-w)*a0[main]+w*b0[main]
                fit=adjust(u,main)
                uv[:,0,main]=fit[:-1];uv[:,1,main]=fit[1:]
            assert np.max(abs(flat(tri)-n[i]))<1.e-5
            if verbose:print('joint',i,g[i],j,len(v),'bad',sum(affected(uv)),'uv',np.ptp(q[i],0)*4096,flush=True)
            drop.append(i);new.extend(tri);tex.extend(uv);ns.extend(flat(tri));owners.extend([g[i]]*len(tri))
            areas.append(dict(face=int(i),source=int(g[i]),edge=j,fractions=v.tolist(),max_uv_change_px=float(abs(old-uv).max()*4096.)))
        assert rows<=1,(i,rows)
    keep=~np.isin(np.arange(len(x)),drop)
    return np.vstack([x[keep],new]),np.vstack([q[keep],tex]),np.vstack([n[keep],ns]),np.r_[g[keep],owners],areas
