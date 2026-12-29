"""Earl 3x5 compatibility lot, Furnald, Hamilton and the chapel. No long-stair overlay."""
from hall_contact import *
from stone_joints import B,C,D,E
from rock_survey import contact
from earl_check import tread,porch
from hamilton_check import entrance,joint,coverage
from chapel_fit import vertical as chapel_scan,crown,tiers
from section_targets import grid
import shapely as sh
def furnald(m,l):
    floor=shoot(m,xy(-32.,32.,-20.,20.,z=-.13,n=1019,m=647),[0.,0.,1.],cut=(-.05004,-.04996))
    assert not any(floor[k]for k in ['miss','off_target','wrong_orientation'])
    crowns=[]
    for y in [-7.65,10.65]:
        for x in np.arange(-3,4)*6.6:
            pts=m.p[(abs(m.p[:,0]-x)<.05)&(abs(m.p[:,1]-y)<.32)]
            assert len(pts)>0
            crowns.append(round(float(pts[:,2].max()),4))
    return dict(ground=floor,dormers=crowns,top=round(float(m.p[:,2].max()),5))
def site(d,k,l,m,w):
    if k==C:return furnald(m,l)
    if k==D:return dict(doors=entrance(m,l),joint=joint(m,l),panes=coverage(w))
    if k==B:return dict(treads=tread(m,False),porch=porch(m,l,False))
    if k==E:return chapel_scan(m)
    raise KeyError(k)
def base(d,e,k):
    meshes=[readmesh(x,k,l)for x in [d,e]for l in range(3)]
    floors=[contact(m)for m in meshes]
    common=sh.intersection_all(floors)
    x,y,X,Y=common.bounds
    z=-.05 if k==C else 0.
    p=xy(x,X,y,Y,z-.21,1087,989)
    p=p[sh.contains_xy(common.buffer(-.001),p[:,0],p[:,1])]
    r=[shoot(m,p,[0.,0.,1.],cut=(z-.00006,z+.00006))for m in meshes]
    print('common',k,len(p),[(i['miss'],i['off_target'],i['wrong_orientation'])for i in r],flush=True)
    return dict(m2=round(common.area,7),floor_m2=[round(f.area,7)for f in floors],hits=r)
def check(d,e,k):
    a=base(d,e,k)
    r=proof(d,e,k,site)
    r['support']=a
    if k==E:r['lights']=tiers(e,True)
    if k==D:
        r['grazing']=[sight(d,e,k,l,8,12)for l in [0,1]]
        assert not any(x['escaped']for row in r['grazing']for x in row.values())
    for i,(old,new)in enumerate(zip(r['before']['elevation'],r['after']['elevation'])):
        print('site_match',k,i,old['site']==new['site'],flush=True)
    return r
def verify(d,e):
    return {k:check(d,e,k)for k in (B,C,D,E)}
if __name__=='__main__':
    d,e=map(P,sys.argv[1:3])
    for k in sys.argv[3:]or [B,C,D,E]:
        try:savej(P('morn210a')/(k+'.json'),check(d,e,k))
        except Exception:
            import traceback
            traceback.print_exc()
