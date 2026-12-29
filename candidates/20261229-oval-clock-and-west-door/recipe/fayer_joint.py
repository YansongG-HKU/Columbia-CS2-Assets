"""Match the oval pane to the existing inner rim and recover the top landing's open returns."""
from return_map import *
from reveal_study import loose
from scipy.spatial import cKDTree
from vertex_move import relocate
from seat_attach import revise
from precision import overlap
S='Columbia/FayerweatherHall'
def pane(m):
    single=[x for x in loose(m)[1] if len(x) in (12,16,24) and abs(m.tri[x,:,1]+7.817).max()<.00005]
    assert len(single)==1
    return single[0]
def near(m,out):
    ix=pane(m)
    p=m.p.copy();o=np.unique(m.t[ix])
    inner=m.groups[[34358,17118][m.level]]
    u=m.tri[inner].reshape(-1,3);rim=np.unique(u[np.abs(u[:,1]+7.832)<.00004],axis=0)
    assert len(o)==[25,17][m.level]and len(ix)==len(o)-1
    keep=abs(p[o,0])+abs(p[o,2]-13.493)>.25
    r=p[o[keep]]
    diff,loc=cKDTree(rim[:,[0,2]]).query(r[:,[0,2]])
    assert max(diff)<.00004 and len(set(loc.tolist()))==len(r)
    p[o[keep]]=rim[loc]
    p[o[~keep],1]=rim[:,1].mean()
    trim=[]
    if not m.level:
        for i,y in zip([6978,6990,8277,8289,12129,12141,13639,13651],[-5.6,-5.6,9.,9.,-5.8,-5.8,8.8,8.8]):
            ids=m.groups[i];assert len(ids)==24
            sel=np.unique(m.t[ids]);ends=sel[np.abs(p[sel,1]-y)<.000035]
            assert len(ends)>=4 and np.all(np.isin(np.flatnonzero(np.isin(m.t,ends).any(1)),ids))
            p[ends,1]+=np.sign(y)*.05
            trim.append(dict(group=i,old_y=y,new_y=round(y+float(np.sign(y))*.05,4),points=len(ends)))
    result=relocate(m,p,out/'edits')
    savej(out/'records'/S/('oval-'+str(m.level)+'.json'),dict(changes=trim,radial_mismatch_m=max(diff),rim_points=len(r),export=result))
    print('pane',m.level,len(r),max(diff),len(trim),flush=True)
def basis(t,q):
    x,y=tangent_basis(t,q,flat(t));return np.stack([x[:,0],y[:,0],normal(t)],1)
def choose(u,v,outer):
    # Domain of each angular cell is a square divided along its diagonal.
    a=np.floor(u*16).astype(int).clip(0,15);z=u*16-a
    if outer:
        # outer wall donors are rear_0, rear_1, front_1 then rear_0, front_1, front_0
        n=1.-v
    else:n=v
    upper=(n>=z)
    b=np.where(upper[:,None],np.c_[1.-n,z,n-z],np.c_[z-n,n,1.-z])
    # First donor triangle ordered as [0,0],[1,0],[1,1]. Second as [0,0],[1,1],[0,1].
    b[~upper]=np.c_[1.-z[~upper],z[~upper]-n[~upper],n[~upper]]
    assert min(b.ravel())>-.000001
    return 17118+a*9+(4 if outer else 0)+upper,b
def band(m,tiles,faces,outer):
    # Parameterize both inner and outer loops monotonically in the same angular frame.
    i=np.arange(12)/12.;j=i+1/12.
    cells=np.stack((np.c_[i,i*0],np.c_[j,j*0],np.c_[j,j*0+1],np.c_[i,i*0+1]),1)
    Q=cells[:,[0,1,2,0,2,3],:].reshape(-1,3,2)
    if outer:Q=Q[:,::-1]
    # Each sample uses its own donor's TBN. Measure normals as deviations in the
    # angular chart so they follow the bevel on the simplified twelve-sided ring.
    def sampler(u,v,M,w,h):
        idx,b=choose(u,v,outer)
        assert np.all(np.isin(idx,m.groups[17118]))
        new_q=np.einsum('ij,ijk->ik',b,m.q[idx])
        src=np.array([[[0.,0.],[1.,0.],[1.,1.]],[[0.,0.],[1.,1.],[0.,1.]]])[(idx-17118)%9%2]
        if outer:src[:,:,1]=1.-src[:,:,1]
        R=basis(m.tri[idx],m.q[idx]);D=basis(m.tri[idx],src)
        data={}
        for role in ROLES:
            val=sample(np.asarray(Image.open(texture(m,role))),new_q,role)
            if role=='Normal':
                n=(val[:,:3]-127.5)/127.5
                n[:,2]=abs(n[:,2])
                local=np.einsum('ij,ijk,ilk->il',n,R,D)
                local[:,2]=np.maximum(.25,local[:,2])
                val[:,:3]=127.5*(1.+local/np.linalg.norm(local,axis=1)[:,None])
            data[role]=encode(val)
        return data
    return tiles.add('rim-outer'if outer else 'rim-bevel',faces,Q,[(96,5),(72,5),(60,4),(48,4),(36,4)],sampler)
def ring(a,m,tiles):
    # Match the measured radial stations. The far mesh combines the face and reveal in one bevel.
    pp=a.tri[a.groups[421]].reshape(-1,3)
    x=a.tri[a.groups[472]].reshape(-1,3)
    r=np.arange(12)*np.pi/6
    def level(t,x,y,z):
        b=np.column_stack([x*np.cos(r),np.full(12,y),13.493+z*np.sin(r)])
        h,p=cKDTree(t).query(b);assert h.max()<.00004
        return t[p].copy()
    ext=level(pp,.91,-7.77,1.05);ext[:,1]-=.14
    inner=level(x,.725,-7.832,.84)
    rear=ext.copy();rear[:,1]=a.tri[a.groups[361],:,1].min()
    rear[:,2]=np.minimum(rear[:,2],a.tri[a.groups[361],:,2].max())
    T=[];Q=[]
    for outer,end in enumerate((inner,rear)):
        t=np.stack([ext,np.roll(ext,-1,0),np.roll(end,-1,0),end],1)[:,[0,1,2,0,2,3],:].reshape(-1,3,3)
        if outer:t=t[:,::-1]
        n=normal(t)
        if outer:assert np.min(np.sum(n*(t.mean(1)-[0,-7.9,13.493]),1))>.87
        else:assert (-n[:,1]).min()>.88
        q=band(m,tiles,t,outer);T.extend(t);Q.extend(q)
    return T,Q,[421]*48
def add_rear(a,m,tiles,T,Q,G):
    x=a.tri[a.groups[143]].reshape(-1,3)
    for i,(left,right) in enumerate([(-12.3,-1.6),(1.6,12.3)]):
        corners=[[left,-12.75,6.4],[left,-12.75,7.4],[right,-12.75,7.4],[right,-12.75,6.4]]
        h,p=cKDTree(x).query(corners);assert max(h)<.00004
        t=x[p][[0,1,2,0,2,3]].reshape(2,3,3)
        src=np.array([8019,16467])if not i else np.array([8252,16700])
        assert np.min(normal(t)[:,1])>.999999 and np.min(normal(m.tri[src])[:,1])>.999999
        assert np.max(cKDTree(t.reshape(-1,3)).query(m.tri[src].reshape(-1,3))[0])<.00003
        q=slot(m,tiles,'rear'+str(i),t,uv_rect(t[:,:,[0,2]]),src,uv_rect(m.tri[src][:,:,[0,2]]),[(100,10),(87,9),(75,8),(54,6),(43,5)])
        T.extend(t);Q.extend(q);G.extend([143]*2)
def build(d,out):
    for l in (0,1):near(asset(d,S,l),out)
    a=asset(d,S,2);m=asset(d,S,1)
    p=a.p.copy()
    def seat(i,axis,y,target):
        loc=np.unique(a.t[a.groups[i]])
        ids=loc[abs(p[loc,axis]-y)<.00003]
        assert len(ids)>1
        p[ids,axis]=target
    seat(472,1,-7.817,-7.832)
    seat(381,1,-7.80,a.tri[a.groups[361],:,1].min())
    seat(183,1,-13.1996,-13.2)
    for i in (173,490):
        seat(i,1,-16.1996,-16.2)
        seat(i,2,-.000493,0.)
    revise(a,p)
    drop=list(ground_caps(a))+list(a.groups[421])
    assert len(drop)==52
    keep=~np.isin(np.arange(len(a.t)),drop)
    tiles=Spare(a,a.q[keep])
    T,Q,G=ring(a,m,tiles)
    add_rear(a,m,tiles,T,Q,G)
    assert len(T)==52
    for typ in ('f2','f4'):
        ct=overlap(np.vstack([a.q[keep],Q]).astype(typ).astype('f8'))['pairs_gt_1e_minus_9']
        assert not ct,ct
    info=a.write(out/'edits',drop,T,Q,flat(np.asarray(T)),sections=G,eps=1.e-7)
    records=tiles.save(out/'edits')
    savej(out/'records'/S/'distant.json',dict(profile=rounded(T),atlas=records,export=info))
    print(info['after'],[(r['label'],r['side'])for r in records['charts']])
if __name__=='__main__':build(*map(P,sys.argv[1:3]))
