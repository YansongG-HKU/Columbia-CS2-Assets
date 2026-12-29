"""Matched ground, roof, windows and visibility on the six re-imported Low Library FBX meshes."""
from rock_survey import xy,shoot,vertical
from rock_visibility import check
from base_footprint import *
from edge_class import classify
from visibility import Wgrid
from planeaudit import test
from support_scan import clusters
from surface import topology
def floor(m):
    t=m.tri
    plane=(m.n[:,2]<-.999)&(t[:,:,2].max(1)<.069)
    assert plane.any()
    return sh.union_all(sh.polygons(t[plane,:,:2]),grid_size=.00001)
def on_glass(m,w,num=29,minimum=.002):
    xyz=(Wgrid(num)@w.tri).reshape(-1,3)
    n=np.repeat(w.n,len(xyz)//len(w.t),axis=0)
    f,h,b=m.cast(xyz,-n)
    face,dist,_=m.cast(xyz,n)
    ok=f>=0
    return dict(points=len(n),no_wall=int((~ok).sum()),more_than_25mm=int((ok&(h>.025)).sum()),too_close=int((ok&(h<minimum)).sum()),
        min_max_mm=(np.array([h[ok].min(),h[ok].max()])*1000.).round(5).tolist(),back=int(((n[ok]*m.n[f[ok]]).sum(1)<.01).sum()),
        frame_under_7mm=int((dist<.007).sum()),cooriented_forward=int(((face>=0)&((m.n[face]*n).sum(1)>.01)).sum()),
        other_face_in_front_20mm=int((dist<.020).sum()),other_face_in_front_300mm=int((dist<.30).sum()),edges=classify(m,w))
from low_grade import K,stair
from low_glass import layer
def run(before,after):
    assets=[[readmesh(p,K,l)for l in range(3)]for p in (before,after)]
    z=xy(-51.8,51.8,-39.8,39.8,z=-.25,n=1010,m=880)
    summary={}
    for name,d,q in zip(('before','after'),(before,after),assets):
        table=summary[name]=[]
        summary[name+'_stair']=stair(q)
        for l,m in enumerate(q):
            w=readmesh(d,K,l,'_Win');g=readmesh(d,K,l,'_Gra')
            base=floor(m)
            r=dict(base_m2=round(base.area,6),common=shoot(m,z,[0.,0.,1.]),
                panes=on_glass(m,w),grass=on_glass(m,g,18,.001),
                column_deck=shoot(m,xy(-.52,.52,-20.18,-16.47,z=7.42,n=81,m=167),[0.,0.,-1.],cut=(6.059,6.061)),
                landing=shoot(m,xy(-11.7,11.7,-31.90,-28.34,z=6.,n=451,m=97),[0.,0.,-1.],cut=(2.399,2.401)),
                crown=shoot(m,xy(-.12,.12,8.88,9.12,z=60.,n=51,m=53),[0.,0.,-1.],cut=(40.,47.)))
            print(name,l,r['base_m2'],r['crown']['low'],r['column_deck']['off_target'],r['landing']['off_target'],flush=True)
            for k in ('panes','grass'):
                u=r[k]
                print(k,u['points'],u['no_wall'],u['back'],u['other_face_in_front_20mm'],u['edges']['return_edges'],u['min_max_mm'])
            real=asset(d,K,l)
            r['faces']={}
            for domain,model in [('binary',soup(real.tri)),('native',m)]:
                rep=test(model)
                r['faces'][domain]=dict(disconnected=int(clusters(model.tri,(.001,))[0]['above']),
                    topology=topology(model.p,model.t,.00001),same=rep['same']['count'],same_m2=rep['same']['pairwise_m2'],
                    opposite=rep['opposed']['count'],opposite_m2=rep['opposed']['pairwise_m2'])
            print(l,'edges',r['faces']['native'],flush=True)
            if name=='after':
                r['exact_visibility']=[check(m,546,17,(1,9,26,52,80,89)),check(m,765,19,(.5,6,18,32,54,73,88))]
                if l==2:r['exact_visibility'].append(check(m,1024,24,(.3,1.9,9,16,25,41,54,78,89)))
                for v in r['exact_visibility']:print('exact',l,v['width'],v['hits'],v['reversed'],v['exact_back_hits'],flush=True)
            table.append(r)
    summary['envelope']=[vertical([assets[0][1],assets[0][2],assets[1][1],assets[1][2]],n)for n in [612,768,1024,1536,2048,3120]]
    for r in summary['envelope']:print(r,flush=True)
    return summary
