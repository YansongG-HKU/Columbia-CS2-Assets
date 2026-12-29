"""Complete the two interrupted supports, preserving shaft heights and the seven existing risers."""
from free_tile import *
from seat_attach import revise
from grade_witness import xy
from reveal_study import loose
K='Columbia/MathematicsHall'
def members(a):
    b=[];top=[];tie=[]
    for g,s in a.groups.items():
        if len(s)!=12:continue
        lo,hi=bounds(a.tri[s]);c=(lo+hi)/2
        if abs(abs(c[0])-3.)>.00004 or abs(c[1]+7.8)>.00004:continue
        for z,v in [([1.2,1.38],b),([5.18,5.42],top),([5.48,5.6],tie)]:
            if np.max(abs(np.array([lo[2],hi[2]])-z))<.00004:v.append((float(c[0]),g,s))
    assert len(b)==len(top)==len(tie)==2
    return sorted(b),sorted(top),sorted(tie)
def atlas(root):
    # One shared 4096 chart, including all occupied triangles from both tiers.
    # Sample consecutive courses of the same return on the rear side of the portico.
    m=asset(root,K,1);a=asset(root,K,0)
    used=np.vstack((a.q,m.q));n=normal(m.tri);t=m.tri
    sel=(n[:,1]<-.99999)&(abs(t[:,:,1]+7.3).max(1)<.00004)&(abs(t[:,:,0].min(1)-2.75)<.00004)&(np.ptp(t[:,:,2],axis=1)>6.3)
    ids=np.flatnonzero(sel);assert len(ids)==2
    q=Spare(m,used,4096,8)
    # 8 distinct islands. Keep an integral grid in both FP16 and FP32.
    x,y,w,h=q.find([(146,82)])
    cols,dx,dy=4,40,48
    q.entries=[];X=[];Y=[];loc={}
    for j in range(8):
        u=24;v=32;p=8
        r=x+j%cols*dx;c=y+j//cols*dy
        if r%2:r+=1
        if c%2:c+=1
        assert r+u+2*p<=x+w+16 and c+v+2*p<=y+h+16
        V,U=np.mgrid[-p:v+p,-p:u+p];U=np.clip((U.ravel()+.5)/u,0.,1.);V=np.clip((V.ravel()+.5)/v,0.,1.)
        X.extend(2.7722+.8556*U);Y.extend(2.6+(j%4)*1.45+1.38*V)
        loc[j]=dict(label='plinth-'+str(j),x=r,y=c,side=[u,v],pad=p)
    p=np.column_stack([X,np.full(len(X),-7.31),Y])
    faces,z,bc=Mesh(m.p,m.t[ids]).cast(p,np.broadcast_to([0.,1.,0.],p.shape))
    assert (faces>=0).all() and max(abs(z-.01))<.00004
    sta=np.array([[1.,0.,0.],[0.,0.,1.],[0.,-1.,0.]])
    data=material(m,ids[faces],bc,sta)
    if data['BaseColor'].shape[1]==4:assert data['BaseColor'][:,3].min()==255
    for j in range(8):
        q.entries.append((loc[j],{k:np.split(v,8,axis=0)[j] for k,v in data.items()}))
    return loc,q,ids.tolist()
def form(a,loc,out):
    old=a.p.copy();p=old.copy();b,head,slab=members(a)
    drop=[];X=[];Q=[];oid=[];records=[]
    for side,((x0,f,s),(_,cap,t),(_,lintel,u)) in enumerate(zip(b,head,slab)):
        lo,hi=bounds(a.tri[s]);assert abs((hi-lo)[:2]-.8556).max()<.00004
        v=np.unique(a.t[s]);bottom=v[p[v,2]<1.201];assert len(bottom)==4
        z=float(a.tri[u,:,2].min());assert abs(z-5.48)<.00003
        top=np.unique(a.t[t]);top=top[p[top,2]>5.419];assert len(top)==4
        landing=xy(x0-.41,x0+.41,-8.21,-7.39,z=1.198,n=39,m=39)
        ids,h,bc=Mesh(a.p,a.t).cast(landing,np.broadcast_to([0.,0.,-1.],landing.shape))
        assert (ids>=0).all() and abs(h-1.198).max()<.00003 and (normal(a.tri[ids])[:,2]>.9999).all()
        p[bottom,2]=0.;p[top,2]=z
        records.append(dict(base=f,top_block=cap,abacus=lintel,z0_m=float(lo[2]),course_m=z,
            previous_cap_m=float(a.tri[t,:,2].max()),unobstructed_rays=len(ids),base_section=rounded([lo[:2],hi[:2]])))
        tri=p[a.t[s]];n=normal(tri)
        for j,N in enumerate(([1,0,0],[0,1,0],[-1,0,0],[0,-1,0])):
            ix=s[n@N>.99999];assert len(ix)==2
            T=p[a.t[ix]]
            S=np.stack([T@np.cross([0.,0.,1.],N),T[:,:,2]],2)
            unit=(S-S.min((0,1)))/np.ptp(S,axis=(0,1))
            chart=loc[4*side+j]
            q=(unit*chart['side']+np.array([chart['x'],chart['y']])+chart['pad'])/4096.
            assert not unsafe(q).any()and np.max(abs(q-q.astype('f2').astype('f8')))<1.e-9
            X.extend(T);Q.extend(q);oid.extend([f]*2);drop.extend(ix.tolist())
        drop.extend(s[n[:,2]<-.99999].tolist())
    assert len(drop)==20 and len(X)==16
    revise(a,p)
    X,Q=np.array(X),np.array(Q)
    assert not (out/'edits'/K/a.name).exists()
    rec=a.write(out/'edits',sorted(drop),X,Q,flat(X),sections=oid,eps=1.e-8)
    savej(out/'records'/K/('column-'+str(a.level)+'.json'),dict(section=records,export=rec))
def build(root,out):
    loc,q,ids=atlas(root)
    for l in [0,1]:form(asset(root,K,l),loc,out)
    info=q.save(out/'edits')
    info['source_faces']=ids
    savej(out/'records'/K/'material.json',info)
    print('Math',ids,sum(x['delta']for x in info['textures'].values()),flush=True)
if __name__=='__main__':build(*map(P,sys.argv[1:3]))
