"""Resolve true co-oriented ties by ownership of the smaller rectangle. Preserve charts, including non-affine pairs."""
from geo import *
from precision import orient
from opaque_base import texture
from rays import bary
from PIL import Image
import shapely as sh
from chart_stops import improve
from wall_box import hide
def rectangles(a,cut):
    t=a.tri;N=normal(t);ints=np.rint(t*1.e4).astype('i4')
    axis=abs(N).argmax(1)
    lo=ints.min(1);hi=ints.max(1);rect=(hi>lo).sum(1)==2
    ok=(abs(N).max(1)>1.-1.e-10)&(np.max(abs(ints*.0001-t),axis=(1,2))<8.e-6)&rect
    ok&=np.min(np.sum(N[:,None]*a.n,2),axis=1)>.99999
    ok&=np.all((ints==lo[:,None])|(ints==hi[:,None]),axis=(1,2))
    if cut:ok[list(cut)]=False
    # Complementary right triangles, with the same diagonal. Reject anything else.
    sign=np.sign(N[np.arange(len(N)),axis]).astype('i4')
    order=np.stack([(axis+1)%3,(axis+2)%3],1)
    u,v=order.T
    i=np.arange(len(t))
    corners=2*(ints[i,:,u]!=lo[i,u,None]).astype('i4')+(ints[i,:,v]!=lo[i,v,None]).astype('i4')
    miss=6-corners.sum(1)
    cells=np.stack([axis,sign,lo[i,axis],lo[i,u],lo[i,v],hi[i,u],hi[i,v],miss],1)
    ids=defaultdict(list)
    for idx in np.flatnonzero(ok):ids[tuple(map(int,cells[idx,:7]))].append(int(idx))
    found=defaultdict(list)
    for row,ix in ids.items():
        if len(ix)%2:continue
        rem=defaultdict(list)
        pairs=[]
        for idx in ix:
            w=int(miss[idx])
            if rem[3-w]:pairs.append((rem[3-w].pop(0),idx))
            else:rem[w].append(idx)
        if len(pairs)*2!=len(ix):continue
        for x in pairs:
            u,v,s,t=row[3:]
            found[row[:3]].append(((s-u)*(t-v),x,row[3:]))
    return found,ints
def candidates(rows):
    for key,options in rows.items():
        if len(options)<2:continue
        fields=sorted(options)
        polys=sh.box(*np.array([a[2]for a in fields]).T)
        i,j=sh.STRtree(polys).query(polys)
        flag=i>j;i=i[flag];j=j[flag]
        r=np.asarray([a[2]for a in fields])
        flag=np.all(np.minimum(r[i,2:],r[j,2:])>np.maximum(r[i,:2],r[j,:2]),axis=1)
        ix=np.lexsort((j[flag],i[flag]))
        losers=defaultdict(list)
        for x,y in zip(i[flag][ix],j[flag][ix]):losers[int(x)].append(int(y))
        for w,better in losers.items():
            yield key,fields[w],polys[w],polys[better]
def tesselate(shape):
    result=[]
    for p in sh.get_parts(shape):
        if p.area<1.e-5:continue
        poly=sh.simplify(p,0)
        if poly.geom_type!='Polygon':return None
        t=sh.constrained_delaunay_triangles(poly)
        xy=sh.get_coordinates(t).reshape(-1,4,2)[:,:3]
        if abs(abs(orient(xy)).sum()*.5-poly.area)>max(1.e-4,poly.area*1.e-10):return None
        result.append(xy)
    return np.vstack(result)if result else np.empty((0,3,2))
def mapped(t,q,shape):
    X=np.c_[t.reshape(-1,2),np.ones(6)]
    A=np.linalg.lstsq(X,q.reshape(-1,2),rcond=None)[0]
    if np.max(abs(X@A-q.reshape(-1,2)))<1.e-7:
        x=tesselate(shape)
        if x is None:return None,None,'affine'
        return x,x@A[:2]+A[2],'affine'
    # Preserve the original diagonal as an atlas boundary.
    out=[]
    for u,r in zip(t,q):
        rem=sh.intersection(sh.Polygon(u),shape)
        x=tesselate(rem)
        if x is None:return None,None,'split'
        if not len(x):continue
        w=bary(np.broadcast_to(u,(len(x)*3,3,2)),x.reshape(-1,2)).reshape(-1,3,3)
        assert w.min()>-1.e-7
        out.append((x,w@r))
    if not out:return None,None,'split'
    x,q=[np.vstack(v)for v in zip(*out)]
    return x,q,'split'
def validate(x,U):
    if x is None or not len(x)or (abs(orient(x))<2.).any():return 'area'
    if U.min()<-1.e-7 or U.max()>1.0000001:return 'bounds'
    p=orient(U.astype('f4').astype('f8'));h=orient(U.astype('f4').astype('f2').astype('f8'))
    if (abs(p)<=2.01e-9).any()or (abs(h)<=2.01e-9).any() or(p*h<=0.).any():return 'uv'
    return None
def trim(a,cut):
    panes,R=rectangles(a,cut)
    invisible=hide(a,cut,panes)
    if invisible:
        panes={k:[x for x in v if x[1][0]not in invisible]for k,v in panes.items()}
    peak=0.;remap=0;larger=[]
    affected=[];new=[];uv=[];owners=[];count=Counter();skipped=Counter()
    removed=0.;skipped_area=0.;edits=[];rejects=[]
    for (ax,sign,z),(area,ix,box),p,earlier in candidates(panes):
        if len(earlier)==1:s=p.difference(earlier[0])
        else:s=p.difference(sh.union_all(earlier))
        if s.is_empty:
            affected.extend(ix)
            count['covered']+=1;removed+=area
            continue
        r=R[list(ix)][:,:,[ (ax+1)%3,(ax+2)%3]]
        q=a.q[list(ix)]
        x,U,kind=mapped(r,q,s)
        gap=area-s.area
        reason=validate(x,U)
        if reason=='uv' and kind=='affine':
            corrected=improve(U,q)
            if corrected is not None and not validate(x,corrected):
                peak=max(peak,float(np.max(abs(U-corrected))));remap+=1
                U=corrected;reason=None
        if reason=='uv' and kind=='affine' and a.k=='Columbia/KentHall' and abs(gap*1.e-8-10.627)<.00001:
            # The two outside breaks of the entrance soffit need a second half-step.
            from uvtex import delta_tex
            corrected=improve(U,q,2)
            if corrected is not None and not validate(x,corrected):
                du=delta_tex(a,U,corrected)
                if max(du.values())<=6.:
                    larger.append(dict(faces=ix,peak_channel_levels={k:round(v,6) for k,v in du.items()}))
                    peak=max(peak,float(np.max(abs(U-corrected))));remap+=1
                    U=corrected;reason=None
        if reason:
            skipped[reason]+=1;skipped_area+=gap
            rejects.append((ix,kind,reason,round(gap*1.e-8,7)))
            continue
        assert abs(abs(orient(x)).sum()*.5-s.area)<max(.0001,s.area*1.e-10)
        xyz=np.zeros((len(x),3,3))
        xyz[:,:,ax]=z;xyz[:,:,(ax+1)%3]=x[:,:,0];xyz[:,:,(ax+2)%3]=x[:,:,1]
        rev=orient(x)*sign<0.
        xyz[rev]=xyz[rev,::-1];U[rev]=U[rev,::-1]
        affected.extend(ix)
        new.append(xyz*.0001);uv.append(U)
        owners.extend([len(new)]*len(x))
        count[kind]+=1;removed+=gap
        edits.append((ix,len(x),round(gap*1.e-8,7)))
    affected=set(affected)
    assert not (cut&affected)
    X=np.vstack(new)if new else np.empty((0,3,3))
    Q=np.vstack(uv)if uv else np.empty((0,3,2))
    return cut|affected|invisible,X,Q,owners,dict(extra_half_step=larger,removed_interior=len(invisible),chart_repairs=remap,peak_shift_uv=round(peak,10),rectangles=sum(len(x)for x in panes.values()),edited=dict(count),removed_m2=round(float(removed)*1.e-8,7),held=dict(skipped),held_m2=round(float(skipped_area)*1.e-8,7),held_examples=sorted(rejects,key=lambda r:-r[-1])[:12],examples=sorted(edits,key=lambda r:-r[-1])[:12],cut=len(affected),new=len(X))
def solid(d,k,l):
    tex=Image.open(texture(d,k,l))
    return tex.mode=='RGB' or (tex.mode=='RGBA' and tex.getextrema()[3][0]==255)
def apply(a,d,out,cut,meta):
    assert solid(d,a.k,a.level)
    cut,X,Q,owners,planes=trim(a,cut)
    meta['ties']=planes
    if cut:
        assert not (out/'edits'/a.k/a.name).exists()
        meta['output']=a.write(out/'edits',sorted(cut),X,Q,flat(X)if len(X)else [],sections=owners,eps=1.e-8)
    savej(out/'records'/a.k/(str(a.level)+'.json'),meta)
    print(a.k,a.level,len(cut),len(X),planes['edited'],planes['removed_m2'],planes['held'],planes['held_m2'],meta.get('output',{}).get('delta_bytes'),flush=True)
