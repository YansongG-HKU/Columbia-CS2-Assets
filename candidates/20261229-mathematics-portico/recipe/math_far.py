"""Keep the hipped roof, restore the portico and stepped entrance with a combined 500-triangle ceiling."""
from building_parts import *
from geo import *
from sharp_shell import sharp
from seat_report import check_sides,loose
from edge_class import classify
from planeaudit import test
K='Columbia/MathematicsHall'
def link(q,r,axis,interior):
    rings=[]
    for i in range(len(q)):
        j=(i+1)%len(q)
        rings.extend([[q[i],q[j],r[j]],[r[j],r[i],q[i]]])
    return oriented(rings,np.array(interior))
def rect(x,y,z):
    return np.array([[-x,1.5-y,z],[x,1.5-y,z],[x,1.5+y,z],[-x,1.5+y,z]])
def short(lo,hi,axis,sign):
    t=box(lo,hi)
    return t[normal(t)[:,axis]*sign<.99999]
def layers(d):
    a=readmesh(d,K,2);M=readmesh(d,K,1);group(a);group(M)
    slab=a.tri[a.groups[0]].round(4)
    assert len(slab)==12
    top=a.tri[a.groups[12]]
    top=top[normal(top)[:,2]>.1].round(4);assert len(top)==6
    body=rect(22.85,8.7,0.)
    b=rect(22.85,8.7,21.9);c=rect(23.8,9.65,22.1);r=rect(23.8,9.65,22.4)
    shoulder=rect(23.2,9.05,22.4)
    assert all(np.min(np.linalg.norm(top.reshape(-1,3)-q,axis=1))<.0002 for q in shoulder)
    assert abs(np.max(a.tri[a.groups[32],:,0])-23.8)<.00005
    wall=link(body,b,2,[0,1.5,10])
    fascia=np.vstack([link(b,c,2,[0,1.5,22.1]),link(c,r,2,[0,1.5,22.25]),link(r,shoulder,2,[0,1.5,22.])])
    # Vectors come from the original transverse section about the entrance. No change to the stair run.
    def find(lo,hi):
        groups=[s for s in M.groups.values() if np.abs(np.r_[bounds(M.tri[s])]-np.r_[lo,hi]).max()<.00006]
        assert len(groups)==1,(lo,hi)
        return M.tri[groups[0]]
    stair=find([-2.4,-9.44,0.],[2.4,-7.2,1.2])
    rise=1.2/7;step=.32
    for i in range(7):
        assert np.min(np.linalg.norm(stair.reshape(-1,3)-[2.4,-9.44+i*step,rise*(i+1)],axis=1))<.00004
    path=[[-9.44,0],[-9.44,rise],[-9.12,rise],[-7.52,1.2],[-7.2,1.2],[-7.2,0]]
    t=solid(path,-2.4,2.4,axis=0)
    steps=t[(normal(t)[:,1]<.9999)&(normal(t)[:,2]>-.9999)]
    lower=[];upper=[];columns=[]
    for x in [-3.,3.]:
        plinth=find([x-.4278,-8.2278,0.],[x+.4278,-7.3722,1.38])
        dial=find([x-.31,-8.11,1.82],[x+.31,-7.49,4.88])
        cap=find([x-.4402,-8.2402,5.48],[x+.4402,-7.3598,5.6])
        lower.append(short([x-.4278,-8.2278,0.],[x+.4278,-7.3722,1.38],2,-1))
        upper.append(short([x-.4402,-8.2402,4.88],[x+.4402,-7.3598,5.6],2,1))
        phi=np.arange(5)*np.pi*2./5.-np.pi/2.
        # Same axis as the fluted section. Balance the lost facets against the median radial profile.
        p=np.stack([x+.31*np.cos(phi),-7.8+.31*np.sin(phi),np.full_like(phi,1.38)],axis=1)
        columns.append(link(p,p+[0,0,3.5],2,[x,-7.8,3.]))
    arch=find([-3.9,-8.45,1.2],[3.9,-7.05,8.665])
    assert abs(arch[:,:,2]-5.6).min()<.00005 and abs(arch[:,:,2]-6.6).min()<.00005
    cornice=short([-3.9,-8.45,5.6],[3.9,-7.2,6.6],1,1)
    return OrderedDict(slab=slab,courses=wall,roof=top,fascia=fascia,steps=steps,
                       plinth=np.vstack(lower),shaft=np.vstack(columns),capital=np.vstack(upper),entablature=cornice)
class Entry(Bake):
    density=dict(slab=.54,courses=1.4,roof=.94,fascia=1.05,steps=1.95,plinth=2.,shaft=1.55,capital=1.7,entablature=2.15)
    reach=dict(slab=(.06,.33,.3),courses=(.38,1.05,.23),roof=(.3,.99,.17),fascia=(.63,1.12,.05),
               steps=(.44,.88,.14),plinth=(.12,.26,.6),shaft=(.23,.52,.09),capital=(.19,.6,.11),entablature=(.26,.57,.11))
def build(d,out,n=5):
    parts=layers(d);t=store(out,K,parts);sharp(out,K)
    m=soup(t);w=readmesh(d,K,2,'_Win')
    cov=test(m)['same'];z=classify(m,w);free=len(loose(m)[1])
    print('Combined',len(t),len(w.t),'same',cov['count'],'free',free,'interior',z,flush=True)
    assert len(t)+len(w.t)<=500 and cov['count']==free==0
    assert not z['interior_over_1mm']
    S=check_sides(m)
    print('Side',S,flush=True)
    assert not S['backs']
    savej(out/'records'/K/'entry.json',dict(parts={k:len(v)for k,v in parts.items()},windows=z,sides=S))
    if n:Entry(d,out/'geo',out,K,1024,6).apply(n)
if __name__=='__main__':build(P(sys.argv[1]),P(sys.argv[2]),int(sys.argv[3]))
