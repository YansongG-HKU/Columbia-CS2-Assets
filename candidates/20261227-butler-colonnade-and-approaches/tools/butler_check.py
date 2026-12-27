"""Butler on actual reopened coordinates. Test sloped approaches, lanterns, shafts, grass and return walls."""
from section_targets import *
from open_probe import probe
from window_match import views
from rays import Mesh
K='Columbia/ButlerLibrary'
def combine(*layers):
    T=np.concatenate([m.tri for m in layers])
    return Mesh(T.reshape(-1,3),np.arange(T.size//3).reshape(-1,3))
def light(m,g):
    q=combine(m,g);lab=tags(q.tri,[.001])[0]
    loose=set(lab[len(m.t):])-set(lab[q.tri[:,:,2].min(1)<.01])
    _,(_,i,j,a,h)=inspect(q)
    conflict=((i<len(m.t))^(j<len(m.t)))&(h>0)
    assert not loose and not conflict.any()
    centers=[-2.56,2.56]
    p=grid(np.linspace(-.155,.155,37),[-25.685],np.linspace(3.122,3.532,75))
    p=np.concatenate([p+[x,0.,0.] for x in centers])
    i,y=cast(m,p,1,1);b,v=cast(g,p,1,1)
    assert ((i>=0)&(b>=0)&(y>v+.005)&(y<v+.046)).all(),(min(y-v),max(y-v))
    return dict(faces=len(g.t),unseated=len(loose),conflicts=int(conflict.sum()),centers_x_m=centers,
                rays=len(i),glass_first=int(sum(y>v)),clearance_mm=np.round([min(y-v)*1000,max(y-v)*1000],4).tolist())
def entry(m,l):
    y=np.linspace(-27.371,-24.509,37)
    x=np.linspace(19.758,30.746,253)
    p=grid(np.r_[-x,x],y,[.695])
    ramps=exact(m,p,.50-.494*(abs(p[:,0])-19.75)/11.)
    slab=exact(m,grid(np.linspace(-19.745,19.745,265),np.linspace(-27.37,-25.418,27),[.576]),.50)
    under=exact(m,grid(np.linspace(-29.74,29.74,326),np.linspace(-24.49,-22.53,34),[-.6]),0.,2,1)
    front=grid(np.linspace(-1.11,1.11,35),[-25.684],np.linspace(.574,3.8,97))
    i,v=cast(m,front,1,1)
    assert ((i>=0)&(v<-24.56)&(v>-24.81)).all()
    band=exact(m,grid(np.linspace(-2.03,2.03,163),[-25.34],np.linspace(4.81,5.448,21)),-25.10,1,1)
    p=grid(np.linspace(-.275,.275,35),[-25.684],np.linspace(6.98,18.924,97))
    p=np.concatenate([p+[x,0.,0.] for x in (np.arange(14)-6.5)*3.9])
    idx,d=cast(m,p,1,1)
    assert ((idx>=0)&(d<-23.84)&(d>-24.15)).all()
    return dict(platform=slab,approaches=ramps,base=under,door_rays=len(i),door_y_m=np.round([min(v),max(v)],6).tolist(),
        name_band=band,columns=14,column_rays=len(d),shaft_y_m=np.round([min(d),max(d)],6).tolist())
def study(prev,root):
    levels=[];layers=[];main=fbx(root,K,0,'_Win')[1]
    for l in range(3):
        m,row=audit(prev,root,K,l)
        q=row['after'];w=fbx(root,K,l,'_Win')[1];f=q['fine_window']
        assert not q['disconnected_groups_above_grade'] and not q['exposed_plate_centers'],q
        assert not (f['below_1mm'] or f['missed_back'] or f['deep_20cm'])
        assert len(w.t)==896 and np.array_equal(w.uv,main.uv) and abs(w.tri-main.tri).max()<.00001
        assert np.allclose(np.ptp(m.p,axis=0),[86.40,55.28,31.4],atol=.00004)
        assert not any(q['topology'][key] for key in ['wrong_pair','collapsed_edges','repeated_triangles'])
        if l<2:row['lanterns']=light(m,fbx(root,K,l,'_Gls')[1])
        else:assert len(m.t)<=500
        row['entrance']=entry(m,l)
        g=fbx(root,K,l,'_Gra')[1]
        p=grid(np.linspace(31.003,42.997,194),np.linspace(-26.997,-23.603,47),[.56])
        p=np.concatenate([p,p*[-1,1,1]])
        row['turf']=exact(g,p,.30)
        row['garden_support']=exact(m,p,.29 if l<2 else .25)
        full=combine(m,g)
        shots,t=probe([(full.p,full.t)],731)
        row['rear_body_with_grass']=dict(views=len(shots),resolution=731,exposed_triangles=int(sum(t[0]>0)),total_m2=round(float(t[0].sum()),7))
        assert sum(t[0])==0,row['rear_body_with_grass']
        row['roof']=exact(m,grid(np.linspace(-17.99,17.99,223),np.linspace(-6.02,16.102,127),[32.]),31.4)
        layers.append((m,w));levels.append(row)
        print(l,q['triangles'],f,flush=True)
    return dict(levels=levels,visible_windows=views(layers,512))
if __name__=='__main__':save(Path(sys.argv[3]),study(Path(sys.argv[1]),Path(sys.argv[2])))
