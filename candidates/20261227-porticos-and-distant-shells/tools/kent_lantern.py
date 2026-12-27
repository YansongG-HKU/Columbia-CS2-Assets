"""Kent: retain front and rear setbacks, portico, ridge, four chimney caps and split approach."""
from shell_parts import *
from morningside_steps import dual_stair
from window_match import data,support,measures
from replace_mesh import rewrite
from review import save,j
from profile_fit import exterior,impacts
from pathlib import Path
from rays import Mesh
import sys
K='Columbia/KentHall'
def column(x):
    y=-7.7
    def square(s,z):return footprint_ring([[x-s,y-s],[x+s,y-s],[x+s,y+s],[x-s,y+s]],z)
    def circle(z):return square(.465,z)
    # Preserve all four podium contacts. One shaft per column runs all the
    # way to its own capital and each capital meets the lintel at z=15.55.
    a=[square(.85,4.4),square(.85,5.54),circle(5.98),circle(14.88),square(.75,15.55)]
    g=drum(a,np.array([x,y]))
    assert not any(topology(*g).values())
    return g
def lamp(x):
    c=np.array([x,-7.30])
    # Original base, neck, lamp housing and crown heights.
    levels=[(.41,4.4),(.11,6.6),(.35,7.6),(.31,8.3)]
    rings=[ring(c,r,z,3,phase=np.pi/2)for r,z in levels]
    rings.append(np.asarray([[*c,8.65]]))
    return drum(rings,c)
def main(mid):
    d=pieces((mid.p,mid.t))
    def section(width,y0,y1,z):
        return footprint_ring([[-width,y0],[width,y0],[width,y1],[-width,y1]],z)
    # Basement, upper brickwork, flared cornice, secondary north bay.
    body=solid([section(*r)for r in [(31.4,-5.85,11.15,0.),(31.4,-5.85,11.15,4.4),
        (31.25,-5.70,11.,4.4),(31.25,-5.70,11.,23.),(32.35,-6.8,12.10,23.8)]])
    wing=solid([section(*r)for r in [(7.95,10.99,14.95,0.),(7.95,10.99,14.95,4.4),
        (7.8,10.99,14.8,4.4),(7.8,10.99,14.8,23.),(8.9,12.10,15.90,23.8)]])
    parts=[d[30170],body,wing,d[216]]
    for k in (236,260,284,308):
        a,b=d[k][0],d[k+12][0]
        parts.append(box([*b.min(0)[:2],a[:,2].min()],b.max(0)))
    parts.append(box([-32.,-11.,0.],[32.,-5.85,4.4]))
    for a,b in ((-32.,-1.6),(1.6,32.)):
        parts.append(box([a,-11.,4.4],[b,-10.5,5.55]))
    parts+=dual_stair(d[30252],26,4.4,-11.)
    parts+=[column(x)for x in (-5.9,-2.4,2.4,5.9)]
    parts+=[box([-7.30,-8.85,15.55],[7.30,-6.3,17.4])]
    # Pair the central four upper treads, retaining the first and last at their source heights.
    steps=[[-8.,4.4]]
    for i,j in [(0,1),(1,3),(3,5),(5,6)]:
        y=-8.+i*.33
        h=4.4+(i+j+1)*.08
        steps.extend([[y,h],[-8.+j*.33 if j<6 else -5.7,h]])
    steps.append([-5.7,4.4])
    v,t=prism(steps[::-1],-3.04,3.04)
    parts.append((v[:,[2,0,1]],t))
    parts.extend([lamp(-4.),lamp(4.)])
    return parts
def glazing(root,row,w,out):
    # Both source tiers contain solid 90 cm x 25 cm pilasters. Restrict
    # clipping to the exact overlap of the six rectangular lights with these
    # two boxes. Interpolate UVs in their original affine charts.
    bounds=[]
    for i in [0,1]:
        body=data(root/'cache',K,row['base'],i)[0]
        shapes=pieces((body.p,body.t))
        for direction in [-1.,1.]:
            low=[2.4*direction-.45,-5.95,5.5];high=[2.4*direction+.45,-5.7,15.]
            blocks=[m for m in shapes.values() if len(m[1])==12 and np.allclose(m[0].min(0),low,atol=.00004) and np.allclose(m[0].max(0),high,atol=.00004)]
            assert len(blocks)==1
            v,t=blocks[0]
            assert not any(topology(v,t).values())
            assert np.min(abs(normal(v[t])).max(1))>.99999
            bounds.append([low,high])
    tri=w.tri.copy();uv=w.uv.copy()
    affected=[]
    for side in [-1.,1.]:
        for z in (5.5,9.6,12.8):
            group=np.flatnonzero((abs(tri[:,:,2].min(1)-z)<.0001)&(tri[:,:,1].max(1)<-5.75)&
                    (tri[:,:,0].mean(1)*side>2.5)&(tri[:,:,0].mean(1)*side<4.05))
            assert len(group)==2
            x=tri[group];r=x.reshape(-1,3)
            assert r[:,1].min()>=-5.95 and r[:,1].max()<=-5.70 and r[:,2].min()>=5.49998 and r[:,2].max()<=15.
            matrix=np.c_[r[:,0],r[:,2],np.ones(len(r))]
            rgb=uv[group].reshape(-1,2)
            chart=np.linalg.lstsq(matrix,rgb,rcond=None)[0]
            assert np.max(abs(matrix@chart-rgb))<1.e-6
            x[:,:,0]=side*np.maximum(2.85,x[:,:,0]*side)
            r=x.reshape(-1,3)
            tri[group]=x
            uv[group]=(np.c_[r[:,0],r[:,2],np.ones(len(r))]@chart).reshape(2,3,2)
            affected.extend(group.tolist())
    # Keep the unchanged seams and face order.
    v=w.p.copy();v[w.t]=tri
    assert np.max(abs(v[w.t]-tri))<1.e-6
    nm=row['base']+'_LOD2_Win.fbx'
    cache=root/'cache'/K/(nm+'.npz')
    rep=rewrite(root/'staged'/K/nm,cache,out/'edits'/K/nm,v,w.t,uv,np.load(cache)['n'].astype('f8'))
    r=Mesh(v,w.t,uv);near=data(root/'cache',K,row['base'],0)[1]
    rep.update(clipped_m2=float(w.area.sum()-r.area.sum()),changed=affected,pilasters= bounds,mid_light_check=measures(r,near))
    print('clip',rep['clipped_m2'],rep['mid_light_check'])
    save(out/'records'/(K+'_Win.json'),rep)
    return r
def run(root,geo,out):
    row=j(root/'index.json')[K]
    mid,_=data(root/'cache',K,row['base'],1)
    old,w=data(root/'cache',K,row['base'],2)
    w=glazing(root,row,w,out)
    parts=main(mid)
    v,t=combine(parts)
    print('parts',[len(f) for p,f in parts],len(t))
    origin=np.concatenate([np.full(len(m[1]),i)for i,m in enumerate(parts)])
    # Do not turn occlusion in a small set of cameras into missing geometry.
    # Every removal below also lies on the foundation, behind solid masonry,
    # under the roof, or at the exact junction of two adjoining parts.
    normals=normal(v[t])
    inside=np.zeros(len(t),bool)
    down=normals[:,2]<-.999
    inside|=(origin>0)&down&(origin!=18)
    inside|=(origin==1)&(normals[:,1]<-.999)&(v[t][:,:,2].max(1)<4.5)
    inside|=(origin==2)&(normals[:,1]<-.45)
    inside|=((origin>=14)&(origin<=17))&(normals[:,2]>.999)
    inside|=(origin==19)&(normals[:,1]>.999)
    a,b,c,d=exterior((v,t),820);win=impacts((v,t),w)
    candidates=np.flatnonzero(inside&((a+b+c+d+win)<1.e-12))
    print('verified',len(candidates),np.bincount(origin[candidates]))
    assert len(candidates)>=len(t)-500
    # Keep the flight intact if there are spare faces. Cut only shielded caps.
    rank=np.where(origin[candidates]==19,1,0)
    remove=candidates[np.argsort(rank,kind='stable')[:len(t)-500]]
    v,t=subset(v,t,~np.isin(np.arange(len(t)),remove))
    print(len(t),topology(v,t),support(w,Mesh(v,t)))
    assert len(t)<=500
    write_geo((v,t),geo/(K+'.npz'))
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
