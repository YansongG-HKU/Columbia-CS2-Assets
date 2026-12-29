"""North entrance at the distant level. Derive the fanlight, canopy and sill from the middle body."""
from geo import *
from planeaudit import test
from collections import OrderedDict
from building_parts import box,soup,Bake,store,oriented
from sharp_shell import sharp
from edge_class import classify
from dodge_return import K
from vertex_move import relocate
from surface import Asset
from seat_report import check_sides
def strip():
    # Four front segments. Offset inner chord ends to circumscribe the
    # retained window rather than clipping the 13-triangle arch.
    R=1.35;z=.35
    def loop(radius):
        e=np.arccos(z/radius)
        t=np.linspace(-e,e,5)
        return np.stack([-16.5+radius*np.sin(t),np.full(5,11.05),3.6+radius*np.cos(t)],1)
    a,b=loop(1.055),loop(R)
    A=a.copy();B=b.copy();A[:,1]=B[:,1]=10.95
    faces=[]
    for i in range(4):
        j=i+1
        t=[]
        for v,w in [(a,b),(b,B),(A,a)]:
            t.extend([[v[i],w[i],w[j]],[w[j],v[j],v[i]]])
        center=np.mean([g[r]for g in [A,B,a,b]for r in [i,j]],0)
        faces.append(oriented(t,center))
    return np.vstack(faces)
def fan(d,k,out):
    a=Asset(d/'staged',d/'cache',k,j(d/'index.json')[k]['base'],2,'_Win')
    ids=[s for s in a.groups.values()if len(s)==13 and np.min(a.tri[s,:,1])>10.]
    assert len(ids)==1
    p=a.p.copy();sel=np.unique(a.t[ids[0]])
    assert np.max(abs(p[sel,1]-10.968))<.00005
    p[sel,1]=10.9555
    return Mesh(p,a.t),relocate(a,p,out/'edits')
def prepare(d):
    k=K;a=asset(d,k,2);t=a.tri.copy()
    assert len(t)==440
    down=(t[:,:,2].max(1)<.001)&(t[:,:,2].min(1)>-.004)&(normal(t)[:,2]<-.999)
    assert down.sum()==10
    # Remove only the buried bottoms on the -50 mm base. Keep the full base.
    t[:,:,1][abs(t[:,:,1]+16.7996)<.00002]=-16.8
    t[:,:,1][abs(t[:,:,1]+13.7998)<.00002]=-13.8
    t[:,:,2][abs(t[:,:,2])<.00002]=0.
    keep=~down;keep[:12]=False
    b=asset(d,k,1)
    def find(lo,hi):
        groups=[s for s in b.groups.values() if np.abs(np.r_[bounds(b.tri[s])]-np.r_[lo,hi]).max()<.00005]
        assert len(groups)==1,(lo,hi)
        return b.tri[groups[0]]
    find([-17.85,10.8,3.6],[-15.15,11.05,4.95])
    find([-18.,10.96,.05],[-15.,11.26,3.65])
    find([-18.4,10.96,3.65],[-14.6,11.56,3.95])
    find([-16.54,10.9615,3.95],[-16.46,10.9955,4.4])
    find([-18.2,10.9,0.],[-14.8,11.22,.05])
    sill=box([-18.2,10.95,0.],[-14.8,11.22,.05])
    leaf=box([-18.,10.96,.05],[-15.,11.26,3.65])
    hood=box([-18.4,10.96,3.65],[-14.6,11.56,3.95])
    bar=box([-16.54,10.9615,3.95],[-16.46,10.9955,4.4])
    outside=np.vstack([sill[normal(sill)[:,2]>-.99],leaf,hood,strip()])
    front=bar[normal(bar)[:,2]>-.99]
    roof=keep&(t[:,:,2].min(1)>20.)
    stair=keep&(np.arange(len(t))>=134)
    main=keep&~(roof|stair)
    return OrderedDict(base=t[:12].round(5),main=t[main],roof=t[roof],south=t[stair],entry=outside,mullion=front)
class Door(Bake):
    density=dict(base=.56,main=1.32,roof=.76,south=1.23,entry=2.,mullion=1.64)
    reach=dict(base=(.11,.23,.3),main=(.5,1.1,.21),roof=(.36,1.18,.11),south=(.25,.46,.19),entry=(.24,.52,.10),mullion=(.02,.041,.2))
def build(d,out,n=5):
    u=prepare(d);t=store(out,K,u);sharp(out,K)
    m=soup(t);w,ed=fan(d,K,out)
    C=test(m)['same'];print('same',C['count'],C['pairs'][:4])
    z=classify(m,w);print(z)
    L=tags(t,(.001,))[0];floating=set(L)-set(L[t[:,:,2].min(1)<.001])
    print('loose',floating)
    s=check_sides(m);print('sides',s,flush=True)
    assert not z['interior']and not C['count']and not floating and not s['backs']
    savej(out/'records'/K/'fan.json',ed)
    if n:Door(d,out/'geo',out,K,1024,6).apply(n)
if __name__=='__main__':build(P(sys.argv[1]),P(sys.argv[2]),int(sys.argv[3]))
