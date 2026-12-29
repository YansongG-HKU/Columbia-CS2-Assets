"""Measure the 3x5 compatibility option and the 3x6 long stair independently.
Never compare either lot as a switching level of the other."""
from section_targets import *
from rays import Mesh
from window_match import views
K='Columbia/EarlHall'
def glass(m,g):
    # The two _Gls pieces are shades on the two torch heads, not wall glazing.
    # Visibility tests on the opaque body ignore both transparent pieces.
    v=np.concatenate([m.tri,g.tri])
    lab=tags(v,[.001])[0]
    exposed=set(lab[len(m.t):])-set(lab[v[:,:,2].min(1)<.01])
    q=Mesh(v.reshape(-1,3),np.arange(v.size//3).reshape(-1,3))
    _,(_,i,j,a,h)=inspect(q)
    conflict=((i<len(m.t))^(j<len(m.t)))&(h>0)
    assert not exposed and not conflict.any()
    return dict(unseated_glass_groups=len(exposed),exposed_body_glass_centers=int(conflict.sum()),glass_triangles=len(g.t),
                bounds_m=np.array([g.p.min(0),g.p.max(0)]).round(5).tolist())
def tread(m,long):
    dg=3. if long else 0.
    n=22 if long else 8
    h=.153 if long else .2
    run=9.3/22 if long else .35
    y=-26. if long else -19.5
    p=grid(np.linspace(-4.52,4.52,95),np.arange(n),np.linspace(.017,run-.017,9))
    z=(p[:,1]+1)*h
    p[:,1]=y+dg+run*p[:,1]+p[:,2];p[:,2]=z+.118
    flight=exact(m,p,z)
    p=grid(np.linspace(-.723,.723,39),np.linspace(-16.685,-15.165,33)+dg,[n*h+.09])
    deck=exact(m,p,n*h)
    wings=[]
    if long:
        for s in (-1,1):
            for a,b,H in [(0,7,1.72),(7,15,2.94),(15,22,4.08)]:
                p=grid(s*np.linspace(4.81,5.71,27),y+dg+np.linspace(a*run+.08,b*run-.091,57),[H+.031])
                # Leave the lamp foot out of the upper coping measurement.
                p=p[np.hypot(p[:,0]-s*5.26,p[:,1]+15.28)>.366]
                wings.append(exact(m,p,H))
    return dict(tread_count=n,levels_m=(np.arange(1,n+1)*h).round(5).tolist(),flight=flight,landing=deck,wings=wings)
def porch(m,l,long):
    dy=3. if long else 0.
    dz=lambda z:3.366+(z-1.6)*(31.45/31.8) if long else z
    p=grid(np.r_[-4.2,-1.4,1.4,4.2],np.linspace(-.23,.23,11),np.linspace(dz(1.606),dz(11.794),191))
    p[:,0]+=p[:,1];p[:,1]=-17.21+dy
    i,h=cast(m,p,1,1)
    good=(i>=0)&(h>-17.17+dy)&(h<-16.203+dy)
    if not good.all():raise ValueError((int((~good).sum()),p[~good][:4],h[~good][:4]))
    aperture=grid(np.linspace(-1.12,1.12,69),[-15.39+dy],np.linspace(dz(1.612),dz(5.74),81))
    g,d=cast(m,aperture,1,1)
    assert (g>=0).all()
    if l<2:assert ((d-dy<=-14.92796)&(d-dy>=-14.97304)).all()
    return dict(continuous_column_rays=len(good),door_rays=len(d),door_y_min_max_m=np.array([d.min(),d.max()]).round(5).tolist())
def study(prev,root,long):
    out={};levels=[];shapes=[];main=fbx(root,K,0,'_Win')[1]
    for l in range(3):
        m,row=audit(root if long else prev,root,K,l)
        if long:del row['before']
        q=row['after'];f=q['fine_window'];w=fbx(root,K,l,'_Win')[1]
        assert not (f['below_1mm'] or f['missed_back'] or f['deep_20cm'])
        assert q['disconnected_groups_above_grade']==0 and not q['exposed_plate_centers']
        assert np.array_equal(w.uv,main.uv)
        row['max_window_xyz_delta_m']=round(float(abs(w.tri-main.tri).max()),8)
        assert row['max_window_xyz_delta_m']<.00001
        assert np.max(abs(m.p[:,0]))<=12 and np.max(abs(m.p[:,1]))<=(24 if long else 20)
        assert abs(m.p[:,2].max()-(34.816 if long else 33.4))<.00005
        row.update(tread(m,long));row.update(porch(m,l,long))
        if l<2:row['lamps']=glass(m,fbx(root,K,l,'_Gls')[1])
        else:assert len(m.t)<=500
        shapes.append((m,w))
        print(K,long,l,q['triangles'],row['flight']['samples'],row['continuous_column_rays'],row['door_rays'],flush=True)
        levels.append(row)
    return dict(scope='3x6 separate 22-rise option' if long else '3x5 original 8-rise footprint only',
        levels=levels,visible_windows=views(shapes,512))
if __name__=='__main__':
    save(Path(sys.argv[3]),study(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[4]=='3x6'))
