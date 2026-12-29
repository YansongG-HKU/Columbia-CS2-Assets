"""Retain the window projection outside proven, closed mullion, canopy and stone sections."""
from plane_clip import *
from surface import topology
from pane_occlusion import opaque
def inside(tri,p):
    # Solid angle of the closed section at a point strictly inside the cell.
    a,b,c=(tri-p).transpose(1,0,2)
    A,B,C=map(lambda x:np.linalg.norm(x,axis=1),(a,b,c))
    d=A*B*C+(a*b).sum(1)*C+(c*b).sum(1)*A+(a*c).sum(1)*B
    winding=np.arctan2((a*np.cross(b,c)).sum(1),d).sum()/(2.*np.pi)
    return bool(abs(winding)>.9)
def silhouette(tri,c,R,n,grid):
    # Construct all plane chords, including intermediate vertices of the
    # tessellated solids. Sample the resulting closed regions independently.
    a=(tri-c)@n
    a[abs(a)<1.e-10]=0.
    b=np.roll(a,-1,axis=1)
    ii,jj=np.where((a<0)!=(b<0))
    frac=a[ii,jj]/(a[ii,jj]-b[ii,jj])
    pts=tri[ii,jj]*(1.-frac[:,None])+tri[ii,(jj+1)%3]*frac[:,None]
    lines=sh.linestrings(((pts-c)@R).reshape(-1,2,2))
    union=sh.union_all(lines,grid_size=grid)
    faces=sh.get_parts(sh.polygonize(sh.get_parts(union)))
    use=[]
    for f in faces:
        z=c+np.array(f.representative_point().coords)[0]@R.T
        if inside(tri,z):use.append(f)
    if not use:raise ValueError(('open profile',desc(tri)))
    return sh.union_all(use,grid_size=grid)
def panel(m,w,q,n,grid=1.e-7,close_edge=False):
    c=w.mean((0,1));R=chart(w,n)
    assert abs((w-c)@n).max()<.00002
    t=(w-c)@R
    reg=sh.union_all(sh.polygons(t))
    assert reg.is_valid and not reg.is_empty
    delta=abs(reg.area-sh.area(sh.polygons(t)).sum())
    assert delta<1.e-6
    lo,hi=bounds(w)
    ix=np.flatnonzero(((m.hi>lo-.0002)&(m.lo<hi+.0002)).all(1))
    y=(m.tri[ix]-w[0,0])@n
    g=np.unique(m.part[ix[(y.min(1)<-.00004)&(y.max(1)>.00004)]])
    pieces=[];base=[]
    for i in g:
        ids=m.groups[i];T=m.tri[ids]
        if section(T,w,n,.0001).length<.0001:continue
        assert not any(topology(m.p,m.t[ids],1.e-5).values()),(i,desc(T))
        piece=silhouette(T,c,R,n,grid)
        pieces.append(piece);base.append(int(i))
    assert pieces
    full=sh.union_all(pieces,grid_size=grid)
    mask=sh.intersection(reg,full,grid_size=grid)
    show=sh.difference(reg,full,grid_size=grid)
    def clean(z):
        # Start at an extremum instead of an interpolated diagonal.
        # A mullion can terminate a few micrometres short of the nominal
        # perimeter due to FBX vertex rounding. Keep these strips out of UVs.
        y=sh.set_precision(z,0).buffer(-.000009,join_style='mitre').buffer(.000009,join_style='mitre') if close_edge else z
        return sh.simplify(sh.normalize(y),.000008,preserve_topology=True)
    old=c+triangulate(clean(mask))@R.T
    face=c+triangulate(clean(show))@R.T
    assert len(old) and len(face),(desc(w),base)
    X=np.c_[t.reshape(-1,2),np.ones(t.size//2)]
    M=np.linalg.lstsq(X,q.reshape(-1,2),rcond=None)[0]
    error=abs(X@M-q.reshape(-1,2)).max()
    assert error<.000003,error
    new_q=np.dstack([(face-c)@R,np.ones((len(face),3))])@M
    check=sh.union_all(sh.polygons((face-c)@R))
    area=check.symmetric_difference(show).area
    assert area<.00013
    return face,new_q,old,dict(old_m2=round(reg.area,8),trim_m2=round(mask.area,8),change_after_simplification_m2=round(area,10),
         closed_hosts=base,uv_fit=round(float(error),10))
def fit(d,r,k,l,out=None,angular=0,debug=False):
    b=asset(r,k,l);m=limits(Mesh(b.p,b.t));m.part=group(m)
    a=windows(d,k,l)
    w=to_mesh(a.tri)
    pending,curved=crossings(m,w)
    assert not curved
    print(k,l,'pending',len(pending),flush=True)
    if not pending:return
    rec={};masked=defaultdict(list);traces={};drops=[];add=[];uv=[];groups=[]
    for i in sorted(pending):
        ix=w.groups[i];v=a.tri[ix];n=w.n[i];q=a.q[ix]
        try:
            face,newq,removed,info=panel(m,v,q,n,close_edge=(k=='Columbia/StPaulsChapel'))
            nq,delta=resolve_u(newq)
            assert delta<=.000245
            test=validate(m,v,removed,n)
            if not test['valid']:print('unsupported',l,i,test,flush=True)
            assert all(normal(face)@n>.999999)
            result=section(near_faces(m,v),face,n,.0001)
            assert result is not None and result.length<.0001,('residual',round(result.length,5))
            info.update(normal=test,u_shift=delta,old=len(v),new=len(face))
            rec[str(i)]=info
            masked[tuple(n.round(7).tolist())].append(removed)
            drops.extend(ix);add.extend(face);uv.extend(nq);groups.extend([i]*len(face))
        except Exception as e:
            if debug:print('error',k,l,i,type(e).__name__,str(e)[:148],flush=True);continue
            raise
    if not len(add):return
    joined=np.concatenate([np.delete(a.q,drops,axis=0),np.array(uv)])
    aa,hh=measure(joined),measure(joined.astype('f2').astype('f8'))
    print('UV',len(rec),len(joined),aa['intersections'],hh['intersections'],round(sum(x['trim_m2']for x in rec.values()),5),flush=True)
    assert sign_ok(joined) and all(z['small']==z['intersections']==0 for z in (aa,hh))
    if angular:
        for s,pieces in sorted(masked.items()):
            z=opaque(m,np.vstack(pieces),np.array(s),density=angular,num=angular*2+2)
            traces[str(s)]=z
            if z['escaped']:print('exposed',k,l,s,z,flush=True)
            if not debug:assert z['escaped']==0
    print('rays',sum(z['count']for z in traces.values()),'escaped',sum(z['escaped']for z in traces.values()),flush=True)
    if out:
        assert not debug and angular and len(rec)==len(pending)
        f=a.write(out/'edits',drops,add,uv,flat(np.array(add)),sections=groups,eps=1e-8)
        savej(out/'records'/k/('windows-'+str(l)+'.json'),dict(level=l,fbx=f,cuts=rec,uv=aa,half=hh,angular=traces))
