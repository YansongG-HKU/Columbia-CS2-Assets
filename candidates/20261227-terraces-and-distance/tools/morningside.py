"""Preserve and reconcile dormers, columns and entrance heights in simplified Columbia FBXs."""
from cornice import *
from profile_fit import exterior,impacts
from rays import Mesh
def column(m):
    p,t=m
    groups=[]
    for z in np.unique(p[:,2].round(3)):
        q=p[np.isclose(p[:,2],z,atol=.00004)]
        xy=q[:,:2]-q[:,:2].mean(0)
        assert len(q)==8
        groups.append(q[np.argsort(np.arctan2(xy[:,1],xy[:,0]))])
    return solid(groups)
def hamilton(s,m):
    parts=pieces(s[''])
    old={i:parts[i] for i in (0,6)}
    meta=top(parts,'HamiltonHall',m[''])
    del parts['new']
    for i,(v,t) in old.items():
        p=v.copy()
        p[p[:,2]>24.,2]=24.8
        parts[i]=p,t
    parts['plate']=prism(meta['rim'],24.8,25.6)
    # Keep the earlier support plane up to the highest LOD2 window,
    # widen only the cap to the actual near/mid 30.10 m outline.
    x=footprint_ring
    for key,inner,upper in [
        (12,[[-31.3,-4.3],[31.3,-4.3],[31.3,12.0],[-31.3,12.0]],[[-31.35,-4.35],[31.35,-4.35],[31.35,12.05],[-31.35,12.05]]),
        ('west',[[-31.3,-12.1],[-24.8,-12.1],[-24.8,-4.3],[-31.3,-4.3]],[[-31.35,-12.15],[-24.75,-12.15],[-24.75,-4.35],[-31.35,-4.35]])]:
        # The 5 mm join is inside the closed envelope and avoids a doubled contacting face.
        inner=np.array(inner)
        if key=='west':
            inner[2:,1]+=.005;upper=np.array(upper);upper[2:,1]+=.005
        parts[key]=solid([x(inner,25.60),x(inner,27.95),x(upper,30.10)])
    for key in (70,130,190,250):parts[key]=column(parts[key])
    return combine(parts.values()),meta
def furnald(s,m):
    parts,info=trial('FurnaldHall',s,m)
    count=0
    for key,(v,t) in list(parts.items()):
        if len(t)!=32:continue
        x0,y0,z0=v.min(0).round(4);x1,y1,z1=v.max(0).round(4)
        assert abs(z1-30.9)<.001
        P,T=prism([[x0,z0],[x1,z0],[x1,30.3],[(x0+x1)/2,z1],[x0,30.3]],-y1,-y0)
        parts[key]=np.c_[P[:,0],-P[:,2],P[:,1]],T
        count+=1
    assert count==14
    info.update(dormers=count)
    return combine(parts.values()),info
def johnjay(s,m):
    parts=pieces(s['']);out=[parts[i] for i in [0,12,18]]
    p,t=parts[6]
    low=shapely.box(*np.r_[p.min(0)[:2],p.max(0)[:2]].round(3))
    low=shapely.orient_polygons(low)
    high=shapely.orient_polygons(low.buffer(.78,join_style='mitre'))
    a,b=[shapely.get_coordinates(f)[:-1] for f in [low,high]]
    b=np.roll(b,-np.linalg.norm(b-a[0],axis=1).argmin(),0)
    b0=solid([footprint_ring(a,0),footprint_ring(a,42.56),footprint_ring(b,42.56),footprint_ring(b,43.36)])
    assert not any(topology(*b0).values());out.append(b0)
    # Intersect each gable with the four measured roof planes, preserving window
    # support 18 mm behind its light layer and the top of the original ridge.
    fronts=[]
    for key in range(48,1456,32):
        v=parts[key+20][0]
        ax=np.argmin(np.ptp(v[:,:2],axis=0))
        norm=np.eye(3)[ax]*np.sign(np.mean(v[:,ax]))
        side=np.cross([0,0,1],norm)
        center=v.mean(0);center[2]=0
        center+=norm*((v@norm).max()-center@norm)
        rim=(parts[18][0]@norm).max()
        factor=2.2/(47.2-43.36)
        h0=43.36+(rim-center@norm)/factor
        assert 43.4<h0<43.74
        def pt(x,z,back=False):
            depth=0 if not back else (z-h0)*factor
            return center+side*x-norm*depth+[0,0,z]
        w=.9;h=45.86
        pts=np.array([pt(-w,h0),pt(w,h0),pt(w,h),pt(-w,h),pt(0,46.46),pt(-w,h,True),pt(w,h,True),pt(0,46.46,True)])
        faces=np.array([[0,1,2],[0,2,3],[3,2,4],[0,3,5],[1,6,2],[3,4,7],[3,7,5],[4,2,6],[4,6,7]])
        normals=normal(pts[faces])
        assert (normals[:3]@norm>.999).all() and (normals[5:,2]>.1).all()
        assert normals[3]@side<-.999 and normals[4]@side>.999
        out.append((pts,faces))
        fronts.append(center.round(4).tolist())
    return combine(out),dict(dormers=len(fronts),face_centers_xy=fronts)
def reduce_parts(n,s,m):
    parts,info=trial(n,s,m)
    if n in ('HavemeyerHall','SchermerhornHall'):
        v,t=pieces(m[''])[191]
        assert len(t)==60 and not any(topology(v,t).values())
        parts[51 if n=='HavemeyerHall' else 50]=(v,t)
        info['semidome_source_mid_face']=191
    if n in ('DodgeHall','FayerweatherHall'):
        base=17 if n=='DodgeHall' else 39
        v,t=parts[base];v=v.round(4)
        x=v[:,0].max();y=v[:,1].min();h=v[:,2].max()
        assert abs((h+1.)-(7. if n=='DodgeHall' else 7.4))<.0001
        # Preserve exactly the 3.20 m central gap, like LOD0 and LOD1.
        p=[(v,t)]
        for x1,x2 in ((-x,-1.6),(1.6,x)):
            p.append(box([x1,y,h],[x2,y+.45,h+1.]))
        parts[base]=boolean(p)
        info['parapets']=[float(x),float(y),float(h),1.6,.45]
    if n=='FayerweatherHall':
        # Left and right cheeks share the 6.40 m elevated landing.
        parts[836]=reduce_mo(prepare(*parts[836]),60,None,0,0.,2)
    g=combine(parts.values())
    if len(g[1])<=500:return g,info
    X,W,Y,B=exterior(g,800)
    win=Mesh(*s['_Win']);wt=impacts(g,win)
    # Protect every eye-level and overhead projection plus every backing and site contact.
    counts=len(g[1])-500
    v,f=g
    N=normal(v[f]);area=Mesh(*g).area
    # Low-visibility sides of small trim are disposable only where they face
    # away from the street, inward or down. Always keep the grade plane.
    penalty=X+W*24+Y*160+wt*500+(v[f,2].min(1)<.01)*180
    penalty+=np.maximum(-N[:,1],0)*area*75+np.maximum(N[:,2],0)*area*100
    penalty+=np.minimum(area,1)*.02
    order=np.argsort(penalty)
    sel=order[:counts]
    info.update(select_cost_max=float(penalty[sel].max()),cut_count=int(counts),masked_support=float(wt[sel].sum()),masked_upper=float(Y[sel].sum()))
    ok=np.ones(len(f),bool);ok[sel]=False
    return subset(v,f,ok),info
def generate(root,out,keys):
 for n in keys:
    try:
        k='Columbia/'+n;r=j(root/'index.json')[k]
        cur,mid=[load_meshes(root/'cache',k,r,z) for z in (2,1)]
        if n=='JohnJayHall':g,info=johnjay(cur,mid)
        elif n=='FurnaldHall':g,info=furnald(cur,mid)
        elif n=='HamiltonHall':g,info=hamilton(cur,mid)
        else:g,info=reduce_parts(n,cur,mid)
        score=Inspector(cur,mid,256)
        rep=score.test(g)
        print(n,len(g[1]),rep['mid']['worst'],rep['win_delta'],rep['win_pair']['lost'],list(topology(*g).values()),info.get('select_cost_max'),flush=True)
        assert len(g[1])<=500
        save(out/(k+'.json'),dict(meta=info,stats=rep))
        write_geo(g,out/(k+'.npz'))
    except Exception:
        import traceback;traceback.print_exc()
if __name__=='__main__':generate(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:])
