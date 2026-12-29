"""Recess only the back of an independently supported rectangular cap. Hold the original on a new disconnect."""
from bar_study import *
from seat_attach import revise
from reveal_study import loose
from support_scan import tags
def key_caps(a,w):
    spec=[(.36,.26,.5),(.50,.30,.55),(.70,.60,.90),(.75,.05,.5375),(.80,.24,.47),(.9,.25,9.50)]
    book={};p=a.p.copy();before=loose(a)[0]
    for i,(s,ix,ids,M,dims,b,f,ang,spread,windows)in crossings(a,w).items():
        x,y,z=dims
        if len(s)!=12 or len(windows)!=1 or not np.all(before[s])or ang<.99999 or spread>.00002:continue
        if min(np.max(abs(np.array(entry)-dims))for entry in spec)>.00061:continue
        if max(abs(M))<.9999999 or abs(M[2])>.00001:continue
        if not .0039<b<.062 or f<.037:continue
        pos=np.unique(a.t[s]);N=np.rint(M)
        q=p[pos]@N
        if np.max(np.minimum(q-q.min(),q.max()-q))>.00002:continue
        r=w.tri[w.groups[int(windows[0])]]@N
        if np.ptp(r)>.00002:continue
        rear=pos[q-q.min()<.00002]
        if len(rear)<3 or np.any(~np.isin(np.flatnonzero(np.isin(a.t,rear).any(1)),s)):continue
        depth=round(float(r.max()-q.min()+.0015),5)
        assert depth>0
        p[rear]+=depth*N
        book[i]=(s,rear,dict(face=i,window=int(windows[0]),depth_mm=round(depth*1000,4),dims=np.round(dims,4).tolist(),hits=len(ix)))
    kept=[];held=[]
    if book:
        # For every candidate retain a path to the base within 1 mm.
        T=p[a.t];L=tags(T,(.001,))[0]
        contact=set(L[T[:,:,2].min(1)<.011])
        for i,(s,ids,record)in book.items():
            if np.isin(L[s],list(contact)).all():kept.append(record)
            else:p[ids]=a.p[ids];held.append(record)
        T=p[a.t];L=tags(T,(.001,))[0]
        assert set(L[before])<=set(L[T[:,:,2].min(1)<.011])
        revise(a,p)
    return dict(count=len(kept),log=kept,held=held)
