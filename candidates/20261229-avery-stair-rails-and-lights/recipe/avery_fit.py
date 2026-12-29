from solid_audit import *
from avery_returns import K
from opaque_base import texture
from palette import sample
from PIL import Image
def levels(root,after):
    result=[]
    for l in range(3):
        a=readmesh(root,K,l)
        def down(x,y,src,sign=-1.):
            p=np.c_[x.ravel(),y.ravel(),np.full(x.size,src)]
            f,h,_=a.cast(p,np.broadcast_to([0.,0.,sign],p.shape))
            return src+sign*h
        footing=[]
        for x,X,y,Y in [(-22.4,-8.8,-7.70,-7.4),(9.15,22.3,-7.70,-7.4),(-22.4,22.5,9.86,10.205),(-22.75,-22.43,-7.,9.),(-2.8,3.3,10.255,14.79)]:
            u,v=np.meshgrid(np.linspace(x,X,231),np.linspace(y,Y,21))
            z=down(u,v,-.68,1.)
            assert (abs(z+.238)<.007).all()
            footing.append(len(z))
        stairs=[]
        for i in range(4):
            u,v=np.meshgrid(np.linspace(-1.542,2.,99),-15.184+.714*i+np.linspace(.025,.689,13))
            z=down(u,v,1.38);err=float(abs(z-(i+1)*.3332).max())
            assert err<.0001
            stairs.append((len(z),round(err*1000.,6)))
        u,v=np.meshgrid(np.linspace(4.84,11.639,183),np.linspace(-12.16,-10.52,57))
        r=down(u,v,1.861);err=abs(r-1.666*(11.674-u.ravel())/(11.674-4.8196))
        assert (err<.01).all()
        result.append(dict(footing=footing,stairs_mm=stairs,ramp=[len(r),round(float(err.max()*1000.),6)]))
    if after:
        mid=readmesh(root,K,1);group(mid)
        expected=np.vstack([mid.tri[mid.groups[i]]for i in (651,657,663,669,675,681)])
        assert abs(a.tri[-72:]-expected).max()<.00001
        result[-1]['maximum_rail_um']=round(float(abs(a.tri[-72:]-expected).max()*1.e6),6)
    rgba=np.array(Image.open(texture(root,K,2)))
    stats=[]
    for x0 in [-1.7492,2.2492]:
        def cast(y,z,side):
            p=np.c_[np.full(len(y),x0+.22*side),y,z]
            f,h,b=a.cast(p,np.broadcast_to([-side,0.,0.],p.shape))
            ok=(f>=0)&(h<.37)
            alpha=sample(rgba,np.einsum('ij,ijk->ik',b,a.uv[f]),'BaseColor')[:,3]
            return int((ok&(alpha>127.5)).sum())
        y=np.linspace(-15.43,-12.109,301);z=np.interp(y,[-15.5172,-12.0424],[2.856,4.5934])
        for sign in [1.,-1.]:
            res=[cast(y,z,sign),cast(y,z-.70,sign),cast(np.full(201,-15.5172),np.linspace(.02,2.81,201),sign),
                 cast(np.full(201,-12.0424),np.linspace(1.72,4.55,201),sign)]
            if after:assert res==[301,0,201,201],res
            stats.append(res)
    return dict(tiers=result,rail_both_directions=stats)
def verify(d,e):
    data=collect(d,e,K,levels)
    assert not any(data['after'][name]['visible'] for name in ['views60','views133'])
    return data
