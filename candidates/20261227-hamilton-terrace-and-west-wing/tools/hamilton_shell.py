"""A single L-shaped return for the old west-wall seam. 8x4 lot with open
planting edges, not added turf. Build to measured mid-tier sections."""
from morningside_shell import *
from collections import defaultdict
from hamilton_detail import K
def ring(z,r,foot=False):
    p=np.array([[-31.3-r,-12.1-r],[-24.8+r,-12.1-r],[-24.8+r,-4.30-r],
                [31.3+r,-4.30-r],[31.3+r,12.+r],[-31.3-r,12.+r]])
    if foot:p[2:4,1]=-4.51
    return footprint_ring(p,z)
def terrace(m):
    walk=[]
    for r in range(4):
        y=-7.59+r*.355
        walk.extend([(y,r*.17),(y,(r+1)*.17)])
    walk.extend([(-4.485,.68),(-4.485,0.)])
    m['steps'].append(prism(walk,0,-5.54,5.54))
    m['ramp'].append(prism([(0.,5.54),(.68,5.54),(.004,13.354),(0.,13.354)],1,-6.49,-4.84,(True,True)))
def rim(x,X,Y):
    def corners(d,h):
        v=d*(Y+15.)/7.8
        return footprint_ring([[x+d,-15+v],[X-d,-15+v],[X-d,Y-v],[x+d,Y-v]],h)
    a,b=corners(0.,0.),corners(.15,0.)
    return np.concatenate([link(a,a+[0.,0.,.08]),link(a+[0.,0.,.08],b+[0.,0.,.08]),link(b+[0.,0.,.08],b),link(b,a)])
def anchored(*args):
    v=box(*args)
    return v[v[:,:,1].min(1)<v[:,:,1].max()-.0001]
def build():
    m=defaultdict(list)
    a=ring(0,.25,True)
    m['base'].append(fill_ring(a,False))
    for role,z,r in [('base',.80,.25),('base',.80,.12),('base',5.40,.12),('belt',5.40,0.),
                    ('wall',24.80,0.),('eave',24.8,.275),('eave',25.1,.275),
                    ('eave',25.1,.605),('eave',25.3,.605),('eave',25.3,1.10),
                    ('eave',25.6,1.10),('eave',25.6,-.12),('attic',29.6,-.12),
                    ('roof',29.6,.05),('roof',30.10,.05)]:
        b=ring(z,r,role=='base' and r==.25)
        m[role].append(link(a,b));a=b
    m['roof'].append(fill_ring(a,True))
    terrace(m)
    for x,X,y in [(-23,-16.2,-7.2),(-10.2,-2.6,-7.77),(2.6,10.2,-7.77),(16.2,30.5,-7.2)]:
        m['border'].append(rim(x,X,y))
    for x in (-3.3,0,3.3):
        m['door'].append(anchored(x-1.415,x+1.415,-4.80,-4.295,.68,5.51))
    for width,y,z,Z in [(5.54,-4.99,5.57,6.12),(5.63,-5.05,15.15,15.84)]:
        m['band'].append(anchored(-width,width,y,-4.20,z,Z))
    for x in (-4.95,-1.62,1.62,4.95):
        m['column'].append(link(band(8,6.10,.31,-4.624)+[x,0.,0.],band(8,15.17,.288,-4.624)+[x,0.,0.]))
    for x in (-5.19,5.19):
        lamp=anchored(x-.241,x+.241,-5.175,-4.411,2.578,3.74)
        m['lamp'].append(lamp)
    return {k:np.concatenate(v)for k,v in m.items()}
if __name__=="__main__":
    root,dest=map(Path,sys.argv[1:3])
    record(root,K,dest,build())
