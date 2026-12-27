from stpaul_shell import *
from scipy.optimize import least_squares
k=Path(sys.argv[1])
m=fbx(k,K,1)[1]
theta,r=np.meshgrid(np.arange(216)*np.pi/108+.004,np.linspace(2.15,8.035,77))
p=np.c_[np.cos(theta.ravel())*r.ravel(),-.95+np.sin(theta.ravel())*r.ravel(),np.full(r.size,42.)]
ray=np.tile([0.,0.,-1.],(len(p),1));z=42.-m.cast(p,ray)[1]
def test(b,prt=False):
    tt=centre(b);t=Mesh(tt.reshape(-1,3),np.arange(tt.size//3).reshape(-1,3))
    h=42.-t.cast(p,ray)[1]
    # Outside the measured eave use the closest valid top. The penalty keeps radius tied to the measured range.
    d=(h-z);g=(h<20)|(z<20)
    good=~g
    if prt:print('post',b,'miss',sum(g),np.percentile(abs(d[good]),[50,80,95,100]))
    d[g]=.35
    return np.r_[d,d*np.abs(d)*2.,np.repeat(b[0]-8.10,200)]
X=[8.135,24.44,6.91,26.67,4.53,27.96]
b=least_squares(test,X,diff_step=.00007,max_nfev=70,bounds=([8.128,24.2,6.,26.1,3.,27.5],[8.176,25.25,7.7,27.44,5.4,28.27]))
test(b.x,True)
