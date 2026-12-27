"""Fit sloped stair cheeks, treads, doors and fixtures to the corresponding exported sections."""
from shell_parts import *
from rays import Mesh
def dual_stair(m,count,h,back):
    # The outer treads rise towards a 3 m landing. Keep both end treads at the
    # precise mid-tier elevations. Average only adjacent pairs between the ends.
    p,t=m
    faces=Mesh(*m)
    outer=1.5+.28*count
    assert np.isclose(p[:,0].max(),outer,atol=.001)
    assert np.isclose(p[:,1].max(),back,atol=.001)
    assert np.isclose(p[:,2].max(),h+.9,atol=.001)
    tops=faces.tri[faces.n[:,2]>.999]
    for i in range(count):
        v=tops[abs(tops[:,:,2].mean(1)-h*(i+1)/count)<.0004]
        assert abs(v[:,:,0].min()+outer-.28*i)<.0002
    line=[[-outer,0.]]
    stops=np.r_[0,np.arange(1,count,2),count]
    assert np.diff(stops).min()==1 and np.diff(stops).max()==2
    for a,b in zip(stops,stops[1:]):
        z=h*(a+b+1.)/(2*count)
        line.extend([[-outer+.28*a,z],[-outer+.28*b,z]])
    line=np.asarray(line[:-1]+[[-x,z]for x,z in reversed(line[:-1])]).round(6)
    A=np.column_stack([line[:,0],np.full(len(line),back-3.),line[:,1]])
    B=A.copy();B[:,1]=back
    sides=panels(A,B)
    assert np.allclose(np.unique(normal(sides)[:,2]),[-1,0,1])
    # Close only the middle section. The two ends abut the ramped guards
    # and the solid platform. Duplicating those areas would cause z-fighting.
    middle=panel([[-1.5,back-3,0],[1.5,back-3,0],[1.5,back-3,h],[-1.5,back-3,h]])
    cheek=[]
    for sign in (-1.,1.):
        xy=np.array([[-outer,0.],[-1.5,0.],[-1.5,h+.9],[-outer,.9]])
        if sign==1:xy=xy[::-1]*[-1,1]
        v,f=prism(xy,3.-back,3.4-back)
        cheek.append((v[:,[0,2,1]]*[1.,-1.,1.],f))
    return [tris([sides,middle]),*cheek]
def flight(d,first,rear):
    # Retain the narrowing profile across the full run of treads. Carry
    # each back edge to the facade, replacing the old projected doorway depth.
    trays=[]
    for k in range(first,first+72,12):
        p=d[k][0];lo,hi=p.min(0),p.max(0)
        trays.append((round(float(hi[0]),3),round(float(lo[1]),3),round(float(hi[2]),3)))
    z0=round(float(d[first][0][:,2].min()),3)
    out=[]
    for i,(w,y,z) in enumerate(trays):
        h=z0 if not i else trays[i-1][2]
        def row(w,y,z):return np.array([[-w,rear,z],[-w,y,z],[w,y,z],[w,rear,z]])
        a=row(w,y,h);b=row(w,y,z)
        out.append(panels(a,b)[:6])
        if i==0:out.append(fill_ring(a,False))
        if i==len(trays)-1:out.append(fill_ring(b))
        else:out.append(panels(b,row(*trays[i+1][:2],z))[:6])
    return tris(out)
def lantern(cx,y,z=6.4):
    profile=[(.45,0),(.115,1.5),(.10,2.9),(.35,3.2),(.32,3.9),(.05,4.25)]
    def square(r,h):return footprint_ring([[cx-r,y-r],[cx+r,y-r],[cx+r,y+r],[cx-r,y+r]],h+z)
    return solid([square(r,h)for r,h in profile])
