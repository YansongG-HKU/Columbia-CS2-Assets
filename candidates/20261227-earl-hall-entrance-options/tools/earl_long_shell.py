"""LOD2 for the independent 22-rise study. Physical risers are retained.
All transformations precede the 3x6-only filename and relative path rewrite."""
from earl_shell import *
import earl_study as ex
def make():
    a=build()
    a.pop('steps')
    a.pop('lamp')
    a.pop('column')
    a.pop('drum');a.pop('dome')
    # Both 12-sided bases carry six panes. Use fewer parallels on the lip.
    p=circ(12,5./np.cos(pi/12),15.87,pi/12)
    b=circ(12,5./np.cos(pi/12),21.386,pi/12)
    lip=circ(8,5.63,22.852)
    c=circ(8,4.67,25.616)
    d=circ(8,1.535,27.862)
    f=circ(8,1.573,30.588);h=circ(4,1.40,31.31)
    a["lantern"]=np.concatenate([link(d,f),weave(f,h),finish(h,[0.,3.45,31.7467])])
    a['drum']=np.concatenate([link(p,b),weave(b,lip)])
    a['dome']=np.concatenate([link(lip,c),link(c,d)])
    cols=[]
    for x in [-4.2,-1.4,1.4,4.2]:
        q=circ(4,.575,1.6,pi/4)+[x,-19.55,0.]
        t=circ(4,.521,11.08,pi/4)+[x,-19.55,0.]
        h=circ(4,.801,11.8,pi/4)+[x,-19.55,0.]
        cols.extend([link(q,t),link(t,h)])
    a['column']=np.concatenate(cols)
    # Plate front is hidden by the last full tread and its cheek walls.
    # Two pilaster back planes are inside the facade at every height.
    V=a['portico'].copy()
    V[:10,:,0]=np.where(V[:10,:,0]<0,-ex.U,ex.U)
    hide=((abs(V[:,:,1]+16.70)<.00001).all(1)&(V[:,:,2].max(1)<1.62))|((abs(V[:,:,1]+14.793)<.00001).all(1))
    assert hide.sum()==6
    a['portico']=V[~hide]
    for k in list(a):
        if k!='border':a[k]=ex.raised(a[k])
    lamps=[]
    for s in [-1,1]:
        p=s*ex.C;v=ex.POST;mid=[p,v-3.45,4.08]
        b=circ(3,.154,0.,pi/2)+mid
        rim=circ(3,.268,3.43,pi/2)+mid
        lamps.extend([link(b,rim),finish(rim,[p,v,7.88])])
    a['lamp']=np.concatenate(lamps)
    t=ex.flight(False)
    a['steps']=t[t[:,:,1].min(1)<ex.Y1-.001]
    a['cheek']=np.concatenate([ex.cheeks(s,False)[0] for s in [-1,1]])
    return {k:v+[0.,3.,0.] for k,v in a.items()}
if __name__=='__main__':record(Path(sys.argv[1]),K,Path(sys.argv[2]),make(),win=1)
