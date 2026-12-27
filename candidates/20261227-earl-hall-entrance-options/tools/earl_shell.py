"""Earl Hall, 3x5 course. Retain the eight sampled treads, crossed roofs,
4 attached columns, 2 open garden borders and the small lantern and finial."""
from morningside_shell import *
from collections import defaultdict
from earl_detail import K
def path(x,X,Y,R,y,Y1):
    return np.array([[-x,y],[x,y],[x,Y],[X,Y],[X,R],[x,R],[x,Y1],
          [-x,Y1],[-x,R],[-X,R],[-X,Y],[-x,Y]])
def course(x,y,u,v,z):return footprint_ring([[x,y],[u,y],[u,v],[x,v]],z)
def rise(n=8,y0=-19.50,y1=-16.70,w0=5.5,w1=4.8,height=1.6):
    # Keep individual horizontal tread and vertical riser lines across the
    # width of the staircase. A shallow taper approximates the stepped cheek.
    path=[]
    for i in range(n):
        y=y0+(y1-y0)*i/n
        path.extend([(y,height*i/n),(y,height*(i+1)/n)])
    path.extend([(y1,height),(y1,0.)])
    a=prism(path,0,-w0,w0)
    a[:,:,0]=np.sign(a[:,:,0])*(w0+(w1-w0)*np.clip((a[:,:,1]-y0)/(y1-y0)*(n/(n-1.)),0.,1.))
    return a
def circ(n,r,z,phase=0):return band(n,z,r,3.45) if not phase else footprint_ring(
    np.stack([r*np.cos(phase+np.arange(n)*2*pi/n),3.45+r*np.sin(phase+np.arange(n)*2*pi/n)],1),z)
def dome(m):
    # Tangents match the six drum windows and eight lantern planes. The
    # non-windowed copper cap can change segment count between parallels.
    a=circ(12,5.000/np.cos(pi/12),15.87,pi/12)
    b=circ(12,5.000/np.cos(pi/12),21.68,pi/12)
    lip=circ(12,5.51,22.81,pi/12)
    c=circ(12,4.60,25.62,pi/12)
    d=circ(8,1.872,27.862)
    e=circ(8,1.46,28.3032)
    f=circ(8,1.573,30.588)
    h=circ(4,1.40,31.31)
    tip=[0.,3.45,31.7467]
    m['drum']+=[link(a,b),link(b,lip)]
    m['dome']+=[link(lip,c),weave(c,d)]
    m['lantern']+=[link(d,e),link(e,f),weave(f,h),finish(h,tip)]
    j=circ(4,.265,31.53)
    m['spike']+=[finish(j,[0.,3.45,33.4])]
def entry(m):
    # Measured lintel, outer pilasters, column footprint and landing.
    m['portico']+=[box(-5.8,5.8,-16.70,-14.79,0.,1.6),
         box(-5.90,5.90,-16.8,-14.78,11.8,15.75)]
    # Both rear caps are inside the masonry.
    for i in [0,1]:
        v=m['portico'][i];m['portico'][i]=v[v[:,:,1].min(1)<v[:,:,1].max()-.001]
    m['gable'].append(prism([(15.742,-5.9),(15.742,5.9),(17.815,0.)],1,-18.8,-16.7))
    for x in (-5.2,5.2):
        m['portico'].append(box(x-.5,x+.5,-16.7,-14.793,1.6,11.8,(False,False)))
    for x in [-4.2,-1.4,1.4,4.2]:
        def xy(r,z):return circ(5,r,z,pi/10)+[x,-19.55,0.]
        m['column'].extend([link(xy(.50,1.60),xy(.464,11.08)),link(xy(.464,11.08),xy(.67,11.80))])
    m['steps'].append(rise())
def grounds(m):
    for s in (-1,1):
        outer=course(6.40,-19.50,11.50,-17.20,0.)
        inner=course(6.55,-19.35,11.35,-17.35,0.)
        a=outer+[0.,0.,.08];b=inner+[0.,0.,.08]
        v=[link(outer,a),link(a,b),link(b,inner)]
        v=np.concatenate(v)*[s,1,1]
        m['border'].append(v if s>0 else v[:,::-1])
        p=circ(3,.416,0.,0. if s>0 else pi)+[s*6.2,-22.35,0.]
        q=circ(3,.145,1.25,0. if s>0 else pi)+[s*6.2,-22.35,0.]
        r=circ(3,.18,2.72,0. if s>0 else pi)+[s*6.2,-22.35,0.]
        h=circ(3,.356,3.45,0. if s>0 else pi)+[s*6.2,-22.35,0.]
        m['lamp']+=[link(p,q),link(q,r),link(r,h),finish(h,[s*6.2,-18.9,3.8])]
def build():
    m=defaultdict(list)
    wall=path(6.85,8.95,-3.8,10.7,-14.8,16.70)
    start=path(7.,9.10,-3.95,10.85,-14.95,16.85)
    a=footprint_ring(start,0.);b=footprint_ring(wall,2.6);c=footprint_ring(wall,15.61)
    m['base']+=[link(a,b),fill_ring(a,False)]
    m['wall']+=[link(b,c)]
    m['roof'].append(prism([(15.54,-7.75),(15.54,7.75),(18.1475,0.)],1,-14.846,17.586))
    m['roof'].append(prism([(-4.70,15.516),(11.60,15.516),(3.45,18.2875)],0,-9.85,9.85))
    dome(m);entry(m);grounds(m)
    return {k:np.concatenate(v) for k,v in m.items()}
if __name__=='__main__':record(Path(sys.argv[1]),K,Path(sys.argv[2]),build(),win=1)
