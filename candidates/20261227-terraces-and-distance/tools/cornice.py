"""Reconcile the imported LOD1 and LOD2 entrance landings, stairs and projecting courses."""
import numpy as np,sys
from pathlib import Path
from shell_parts import *
from rays import Mesh
from arch_fit import Inspector,load_meshes
from review import j,save
from solver import reduce_mo
from mesh_choice import mesh
import shapely
eaves={
 'FayerweatherHall':([6,17,28],[12,23,34],23.8,.95),
 'HamiltonHall':([0,6],[],25.6,.98),
 'SchermerhornHall':([6,17,28],[12,23,34],26.2,.95),
 'HavemeyerHall':([6,29],[13,24,35],34.2,.95),
 'FurnaldHall':([6],[10],28.2,.95),
}
def stair(source,per_side,keep_caps=True):
    v,t=source
    z=round(v[:,2].max(),4)
    y,y1=[round(r,4) for r in (v[:,1].min(),v[:,1].max())]
    outer=round(v[:,0].max(),4)
    inner=1.50
    count=(len(t)-4)//16
    assert count*16+4==len(t) and per_side<=count
    if keep_caps and per_side==count:return source
    z0=0.
    def x(i):return outer-(outer-inner)*i/count
    indices=np.round(np.linspace(0,count,per_side+1)).astype(int)
    line=[(-outer,z0)]
    for q,r in zip(indices,indices[1:]):
        h=round(z*r/count,6)
        line+=[(-x(q),h),(-x(r),h)]
    full=np.array(line[:-1]+[(x,h) for x,h in [(a*-1,b) for a,b in line[:-1][::-1]]])
    # Preserve both outermost risers and the horizontal centre landing.
    if keep_caps:
        V,F=prism(full[::-1],-y1,-y)
        return np.column_stack([V[:,0],-V[:,2],V[:,1]]),F
    a=np.c_[full[:,0],np.full(len(full),y),full[:,1]]
    b=a.copy();b[:,1]=y1
    # The straight vertical backs are hidden by the unbroken plinth. The
    # lower 1.50 m on each side faces the central opening of the paired balustrades.
    sides=panels(a,b)
    assert np.sum(normal(sides)[:,2]>.999)==2*(2*per_side-1)
    center=panel([[-inner,y,0.],[inner,y,0.],[inner,y,z],[-inner,y,z]])
    assert normal(center)[0,1]<0
    return tris([sides,center])
def terrace(d,base,s,h,count):
    v,t=d[base]
    v=v.copy();sel=v[:,2]>h+.5
    assert sel.sum()==4 and np.max(abs(v[sel,2]-h-1.))<.0001
    v[sel,2]=h;d[base]=v,t
    d[s]=stair(d[s],count,False)

def top(D,n,mid):
    ids,roof,h,ext=eaves[n]
    def poly(v):
        return shapely.box(*np.r_[v.min(0)[:2],v.max(0)[:2]].round(3))
    if n=='HavemeyerHall':
        union=shapely.Polygon([(-31.6,-20.05),(-13.7,-20.05),(-13.7,-17.85),(9,-17.85),(9,-20.45),(31.6,-20.45),(31.6,28.55),(9,28.55),(9,7.55),(-31.6,7.55)])
    else:union=shapely.union_all([poly(D[i][0]) for i in ids]).simplify(.001)
    assert union.geom_type=='Polygon'
    union=shapely.orient_polygons(union)
    lower=shapely.get_coordinates(union)[:-1]
    # Orthogonal miter offsets from the measured horizontal LOD1 cornice widths.
    e=np.roll(lower,-1,axis=0)-lower
    delta=(np.sign(e)+np.sign(np.roll(e,1,axis=0)))[:,[1,0]]*[1,-1]
    upper=lower+ext*delta
    outline=shapely.Polygon(upper)
    assert outline.is_valid
    ref=Mesh(*mid)
    cap=ref.tri[abs(ref.tri[:,:,2]-h).max(1)<.001]
    refXY=cap[:,:,:2].reshape(-1,2)
    error=np.max(abs(np.r_[refXY.min(0),refXY.max(0)]-np.r_[upper.min(0),upper.max(0)]))
    assert error<=.15,(n,error,refXY.min(0),refXY.max(0),upper.min(0),upper.max(0))
    wall=solid([footprint_ring(lower,0),footprint_ring(lower,h-.8),footprint_ring(upper,h-.8),footprint_ring(upper,h)])
    assert not any(topology(*wall).values())
    for i in ids:del D[i]
    mass=[wall]
    for i in roof:
        v,t=D.pop(i)
        v=v.round(4)
        v[abs(v[:,2]-h)<.01,2]=h
        mass.append((v,t))
    D['new']=boolean(mass) if len(mass)>1 else wall
    return dict(height=h,projection_m=ext,observed_extents=refXY.min(0).round(3).tolist()+refXY.max(0).round(3).tolist(),body=lower.tolist(),rim=upper.round(3).tolist())
def trial(n,s,m):
    d=pieces(s[''])
    meta={}
    if n=='DodgeHall':
        terrace(d,17,108,6.0,35)
    if n=='FayerweatherHall':
        terrace(d,39,84,6.4,11)
    if n in eaves:meta['eave']=top(d,n,m[''])
    return d,meta
def main(root,out,keys):
 for name in keys:
    k='Columbia/'+name
    r=j(root/'index.json')[k]
    s,m=[load_meshes(root/'cache',k,r,i) for i in [2,1]]
    try:
        d,meta=trial(name,s,m)
        g=combine(d.values())
        title=name+' '+str(len(g[1]))
        score=Inspector(s,m,256)
        rep=score.test(g)
        print(title,rep['mid']['worst'],rep['win_delta'],rep['win_pair']['lost'],topology(*g),flush=True)
        write_geo(g,out/(k+'.npz'))
        save(out/(k+'.json'),dict(components={str(a):len(v[1]) for a,v in d.items()},meta=meta,stats=rep))
    except Exception:
        import traceback;traceback.print_exc()
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:])
