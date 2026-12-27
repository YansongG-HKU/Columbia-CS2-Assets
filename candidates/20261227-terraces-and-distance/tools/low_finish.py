"""Low Library reduced shell and radial crown from the corrected LOD1 ring heights."""
from low_shell import *
import shapely
from rays import Mesh
from window_match import support
def remove(m,fn):
    v,t=m
    return subset(v,t,~fn(v[t]))
def make(d,bw=.0,rise=23.95,rails=1,prismcols=0,counts=(12,14,14,10,5,5),show=False):
    v,t=lowplan()
    # The footprint is fully inside the 2.40 m terrace by 15 mm.
    use=(t>=0).all(1)&(v[t,2].max(1)>2.4)&(v[t,2].min(1)<22.84)
    a=np.array([[-17,-16],[17,-16],[17,-6],[29.25,-6],[29.25,24],[15,24],
        [15,38.25],[-15,38.25],[-15,24],[-29.25,24],[-29.25,-6],[-17,-6]],'f8')
    e1=a-np.roll(a,1,axis=0);e2=np.roll(e1,-1,axis=0)
    w=(np.sign(e1)+np.sign(e2))[:,[1,0]]*[1,-1]
    high=v[:,2]>22.84
    v[high,2]=rise
    for u,delta in zip(a,w):v[high&(abs(v[:,:2]-u).max(1)<1e-4),:2]+=bw*delta
    main=subset(v,t,use)
    lip=footprint_ring(a+w*bw,rise)
    roof=footprint_ring(a-w*.6,22.85)
    from low_slope import rebuilt as cap
    parts=[main,cap(lip)]
    # Omit only the lower cap inside the main roof and the two column ends
    # touching the portico at 6.06/16.80. Keep all lower edges on the terrace.
    top=remove(crown(d,counts),lambda tri:tri[:,:,2].max(1)<19.61)
    def no_floor(m):
        return remove(m,lambda tri: normal(tri)[:,2]<-.999999)
    # Keep all ground-level bottoms. Omit the undersides of the seated steps, portico
    # and balustrade. The central portico block entirely covers the bottom of part 28.
    ground,step=seating()
    step=remove(no_floor(step),lambda tri:(normal(tri)[:,1]>.99)&(tri[:,:,2].max(1)<6.061))
    parts.extend([top,ground,step,no_floor(d[22]),no_floor(d[28]),d[49]])
    # Full-plan return of the upper cornice. Use a shallow upward-facing bevel at
    # distance. The inner edge reaches 19.60, the back side is not a second face.
    inner=footprint_ring(a,19.60)
    outer=footprint_ring(a+w*.95,19.30)
    parts.append(tris([panels(outer,inner)]))
    for col in columns(d):
        v,t=col
        if prismcols:
            r=[]
            for h in (6.06,16.8):
                q=v[abs(v[:,2]-h)<.001]
                x,y,z=q.mean(0)
                half=abs(q[:,1]-y).max()
                r.append(ring([x,y],half*1.32,z,3,np.pi/2))
            parts.append(solid(r))
        else:parts.append(remove(col,lambda tri:np.ptp(tri[:,:,2],axis=1)<.001))
    if rails:
        # Keep the upper rail limit by uniting the lowest course and
        # horizontal coping into the footprint of the existing balustrade.
        xy=[[-51.9,-31.6],[-51.3,-31.6],[-51.3,39.3],[51.3,39.3],[51.3,-31.6],[51.9,-31.6],[51.9,39.9],[-51.9,39.9]]
        rail=prism(xy,2.385,3.50)
        parts.append(no_floor(rail))
    if show:print([len(m[1]) for m in parts])
    return combine(parts)
def main(root,out):
    row=j(root/'index.json')[K]
    cur,mid=[load_meshes(root/'cache',K,row,l) for l in (2,1)]
    grade=Inspector(cur,mid,384)
    d=pieces(cur[''])
    m=make(d,show=True)
    print(len(m[1]),topology(*m),grade.test(m));print(support(grade.win,Mesh(*m)))
    assert len(m[1])<=500
    write_geo(m,out/(K+'.npz'))

def seating():
    def cross(yz,x0,x1):
        p,t=prism(yz,x0,x1)
        return p[:,[2,0,1]],t
    ground=cross([[-40.,0.],[40.,0.],[40.,2.4],[-32.,2.4],[-38.,.03],[-40.,.03]],-52.,52.)
    steps=cross([[-28.1,2.4],[-20.25,2.4],[-20.25,6.06]],-14.4,14.4)
    gd=[ground];sd=[steps]
    for d in (-1,1):
        x1,x2=sorted([d*49.5,d*52])
        gd.append(box([x1,-38.,0],[x2,-32.,3.3]))
        a,b=sorted([d*13.1,d*14.4])
        sd.append(box([a,-28.1,2.4],[b,-20.25,6.86]))
    return boolean(gd),boolean(sd)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
