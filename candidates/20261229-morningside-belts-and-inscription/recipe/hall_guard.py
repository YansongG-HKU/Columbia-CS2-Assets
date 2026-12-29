"""Independent outward visibility of proposed cuts. Geometry and any BaseColor alpha contribute."""
from slabs import *
from reveal209 import panel,cross,limits
from masked_views import texture_a
from section_views import angular
from ac_double import verify as direct
from reg_witness import windows
def sight(old,d,k,l,s=14,n=20):
    m=readmesh(d,k,l);w=readmesh(old,k,l,'_Win');a=raw(old,k,l,'_Win')
    limits(m);group(w)
    T,curve=cross(m,w);assert not curve
    alpha=texture_a(d,k,l)
    info={}
    for i,_,_ in T:
        t,q,lost,c=panel(m,w,a,k,i)
        normal=w.n[i]
        vis=angular(m,lost,normal,alpha,s,n)
        if vis['escaped'] and vis['escaped']<41 and alpha is None:
            vis['direct']=direct(m,lost,normal,s,n)
        info[str(i)]=dict(m2=c['trim'],rays=vis,escaped=vis.get('direct',vis)['escaped'],
            min_xyz=np.round(lost.min((0,1)),6).tolist(),max_xyz=np.round(lost.max((0,1)),6).tolist())
    print(k,l,len(T),sum(r['rays']['count']for r in info.values()),sum(r['escaped']for r in info.values()),[i for i in info if info[i]['escaped']][:6],flush=True)
    return info
def minute(d,k,l,r=38):
    m=readmesh(d,k,l);w=readmesh(d,k,l,'_Win')
    from visibility import Wgrid
    q=Wgrid(r)
    points=(q@w.tri).reshape(-1,3)
    N=np.repeat(w.n,len(q),axis=0)
    f,h,_=m.cast(points,N)
    ids=np.flatnonzero((f>=0)&(h<.007))
    group(m);group(w)
    g=group(m);a=group(w)
    for x in np.unique(g[f[ids]]):
        i=ids[g[f[ids]]==x];p=points[i]
        print('near',x,len(i),np.unique(a[i//len(q)]),np.round(bounds(p),4).ravel(),np.round(bounds(m.tri[m.groups[x]]),4).ravel(),np.round(np.unique(m.n[f[i]].round(4),axis=0),3),flush=True)
if __name__=='__main__':
    for k,d in [(A,'cgr4'),(B,'c210e'),(C,'c210f'),(D,'c210h')]:
        for l in [0,1,2]:
            r=P(d+'-test')
            result=sight(P('v208'),r,k,l)
            savej(P('guard209')/k/(str(l)+'.json'),result)
            if k==B:minute(r,k,l)
