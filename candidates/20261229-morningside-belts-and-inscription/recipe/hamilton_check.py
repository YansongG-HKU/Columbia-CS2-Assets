"""Reopened FBX only. Verify the native west return, the 3x front entrance and wall glass."""
from section_targets import *
from hamilton_detail import K
from window_match import views
from raster_followup import check
from rays import Mesh
def lamps(m,g):
    p=np.concatenate([m.tri,g.tri])
    labels=tags(p,[.001])[0]
    loose=set(labels[len(m.t):])-set(labels[p[:,:,2].min(1)<.01])
    q=Mesh(p.reshape(-1,3),np.arange(p.size//3).reshape(-1,3))
    _,(_,i,j,a,h)=inspect(q)
    conflict=((i<len(m.t))^(j<len(m.t)))&(h>0)
    assert not loose and not conflict.any()
    return dict(faces=len(g.t),unseated=len(loose),conflicts=int(conflict.sum()),centers_x_m=[-5.19,5.19])
def entrance(m,l):
    p=grid(np.linspace(-5.508,5.508,153),np.arange(4),np.linspace(.009,.346,10))
    z=(p[:,1]+1)*.17
    p[:,1]=-7.59+.355*p[:,1]+p[:,2];p[:,2]=z+.058
    stair=exact(m,p,z)
    platform=exact(m,grid(np.linspace(-5.53,5.53,87),np.linspace(-6.514,-4.873,38),[.71]),.68)
    a=grid(np.linspace(5.5407,13.3533,259),np.linspace(-6.487,-4.843,21),[.74])
    h=.68-(a[:,0]-5.54)*.676/7.814
    ramp=exact(m,a,h)
    p=grid(np.linspace(-.725,.725,35),np.linspace(.707,4.295,57),[-5.095])
    p=p[:,[0,2,1]]
    p=np.concatenate([p+[x,0.,0.] for x in (-3.3,0,3.3)])
    i,y=cast(m,p,1,1)
    assert np.all((i>=0)&(y<-4.600)&(y>-4.805))
    p=grid(np.linspace(-.194,.194,17),[-5.204],np.linspace(6.125,15.138,181))
    p=np.concatenate([p+[x,0.,0.] for x in (-4.95,-1.62,1.62,4.95)])
    idx,d=cast(m,p,1,1)
    ok=(idx>=0)&(d<-4.732)&(d>-5.033)
    assert ok.all(),(l,p[~ok][:4],d[~ok][:4])
    head=exact(m,grid(np.linspace(-5.624,5.624,155),[-5.50],np.linspace(15.31,15.828,11)),-5.05,1,1)
    return dict(steps_m=[.17,.34,.51,.68],tread=stair,platform=platform,ramp=ramp,ramp_seat_m=[5.54,.68],
        ramp_toe_m=[13.354,.004],door_rays=len(y),door_y_span_m=[round(float(y.min()),6),round(float(y.max()),6)],
        shafts=len(d),name_band=head)
def coverage(w):
    # Count physically separate openings from paired, triangulated window sheets.
    from components import components
    groups=components(w.p,w.t,.0001)
    centers=np.array([w.tri[g].mean((0,1))for g in groups])
    x,y,z=centers.T;front=(y< -4.21)&(y> -4.62)&(abs(x)<30.)
    assert not np.any(front&(x< -24.69))
    east=front&(x>25.33)
    assert east.sum()==16 and len(centers)==372
    got=centers[front&(z<8.61)&(z>6.)]
    assert np.allclose(sorted(got[:,0]),3.3*np.arange(-7,10),atol=.00004)
    return dict(groups=len(centers),facing_court=int(front.sum()),east_recovered=int(east.sum()),
                first_upper_span_x_m=np.sort(got[:,0]).round(4).tolist())
def joint(m,l):
    # Stay off the six thin stone courses. The +X first hit along the
    # straight return must come from the same plane on both sides of the seam.
    report=[]
    for z,Z,x,y in [(1.014,1.371,-31.42,-4.42),(5.503,5.868,-31.34,-4.34),
                    (10.53,11.04,-31.3,-4.30),(26.17,28.56,-31.18,-4.18),(29.61,30.09,-31.35,-4.35)]:
        if l==2 and z==5.503:x=-31.30
        p=grid([-32.73],np.linspace(y-.255,y+.255,65),np.linspace(z,Z,43))
        report.append(exact(m,p,x,0,1))
    return report
def study(prev,root):
    levels=[];main=fbx(root,K,0,'_Win')[1];layers=[]
    for l in range(3):
        m,row=audit(prev,root,K,l)
        q=row['after'];f=q['fine_window'];w=fbx(root,K,l,'_Win')[1]
        assert not (f['below_1mm'] or f['missed_back'] or f['deep_20cm'])
        assert not q['disconnected_groups_above_grade'] and not q['exposed_plate_centers']
        assert np.array_equal(w.uv,main.uv) and abs(w.tri-main.tri).max()<.00001
        assert np.allclose(np.ptp(m.p,axis=0),[64.8,28.1,30.1],atol=.00004)
        assert not any(q['topology'][key] for key in ['wrong_pair','collapsed_edges','repeated_triangles'])
        row['lights']=coverage(w)
        row['entry']=entrance(m,l)
        row['west']=joint(m,l)
        if l<2:row['glass']=lamps(m,fbx(root,K,l,'_Gls')[1])
        else:assert len(m.t)<=500
        row['roof']=exact(m,grid(np.linspace(-31.09,-25.12,62),np.linspace(-4.884,-3.58,127),[31.]),30.10)
        layers.append((m,w))
        levels.append(row)
        print(l,q['triangles'],row['lights'],f,flush=True)
    follow=check([m for m,w in layers],supersample=21)
    assert not follow['rear'] and not follow['misses']
    return dict(levels=levels,raster_cell=follow,visible_windows=views(layers,512))
if __name__=='__main__':save(Path(sys.argv[3]),study(Path(sys.argv[1]),Path(sys.argv[2])))
