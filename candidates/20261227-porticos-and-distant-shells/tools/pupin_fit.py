"""Find a radial profile that keeps the 12 original rim corners and the exact apex."""
from pupin_finish import *
from scipy.optimize import minimize
def profile(old,mid):
    center=np.array([-5.,-1.])
    h=old[0][:,2].min()
    tip=old[0][:,2].max()
    def shell(x):
        r1,z1,r2,z2=x
        rings=[ring(center,2.75,h,12),ring(center,r1,z1,12,phase=np.pi/12),ring(center,r2,z2,7),np.array([[*center,tip]])]
        return drum(rings,center,cap=(False,True))
    a,r=np.meshgrid((np.arange(116)+.25)*np.pi/58,(np.linspace(.001,1,26)**.65)*2.622)
    p=np.stack([center[0]+r*np.cos(a),center[1]+r*np.sin(a),r*0+57.],-1).reshape(-1,3)
    ray=np.broadcast_to([0.,0.,-1.],p.shape)
    ref=mid.cast(p,ray)[1]
    def cost(x):
        z=Mesh(*shell(x)).cast(p,ray)[1]
        mask=np.isfinite(z)
        return np.mean(abs(z[mask]-ref[mask])**2)+np.mean(abs(z[mask]-ref[mask])**4)*15+np.mean(~mask)*10.
    res=minimize(cost,[2.65,55.,1.6,56.2],method='Powell',
                 bounds=[(2.45,2.735),(54.65,55.52),(1.15,2.01),(55.85,56.55)],options=dict(maxiter=12,xtol=.00005))
    return res.x.round(6)
def make_v2(root,out):
    row=j(root/'index.json')[K];old,w=data(root/'cache',K,row['base'],2);mid,_=data(root/'cache',K,row['base'],1)
    d=pieces((old.p,old.t))
    r1,z1,r2,z2=profile(d[116],mid)
    print(r1,z1,r2,z2,flush=True)
    def shell(id):
        a,b=d[id][0],d[id+44][0];center=(b.min(0)+b.max(0))[:2]/2
        radius=np.linalg.norm(a[:,:2]-center,axis=1).max()
        h=b[:,2].min()
        rings=[ring(center,radius,a[:,2].min(),8),ring(center,radius,h,8),ring(center,2.75,h,12),
               ring(center,r1,z1,12,phase=np.pi/12),ring(center,r2,z2,7),np.array([[*center,b[:,2].max()]])]
        return drum(rings,center)
    v=d[6][0]
    main=prism(v[[0,4,22,18,16,12,14,10],:2],v[:,2].min(),v[:,2].max())
    a=d[764][0];cornice=prism(a[24:32,:2][::-1],a[:,2].min(),a[:,2].max())
    parts=[d[0],main,d[48],d[60],shell(72),shell(306),cornice]+[d[k]for k in sorted(d)if 540<=k<764]
    g=combine(parts)
    assert len(g[1])==500 and not any(topology(*g).values())
    write_geo(g,out/(K+'.npz'))
    save(out/(K+'.json'),dict(radial_levels=[[r1,z1],[r2,z2]],center_xy=[[-5.,-1.],[5.,-1.]],topology=topology(*g)))
if __name__=='__main__':make_v2(*map(Path,sys.argv[1:]))
