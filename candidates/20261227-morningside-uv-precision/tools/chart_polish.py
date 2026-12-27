"""Align the few high-error remaps with donor pixel centers, keeping the original
tangent axis, the same 4096-page, all untouched charts and the original mip footprint."""
from primary_pack2 import free
from guard25_01 import *
from surface import indexed
import shapely as sh
from PIL import Image
import traceback
def best_coords(v,start,n):
    length=float(np.ptp(v));assert length>0
    scale=max(1,int((n-1.22)/length))
    scales=sorted(set(max(1,scale-h)for h in [0,1,2,3,5,8,scale//3,scale//2]))
    # Neighbouring power-of-two factors keep subpixel vertical charts stable.
    if length<.025:scales.append(max(1,int(2**math.floor(math.log2(scale)))))
    out=[]
    for f in scales:
        raw=(v-.5)*f
        base=raw-math.floor(min(raw))+.5+start
        for extra in range(4):
            z=(base+extra).astype('f4').astype('f8')
            if z.max()>start+n-.47:continue
            b=z.astype('f2').astype('f8')
            if np.ptp(b)<=.001:continue
            adj=np.sqrt(np.mean((b-z)**2))/f
            out.append((float(adj),f,z))
    return sorted(out,key=lambda s:(s[0],-s[1]))[:9]
def propose(q,used,grid,pad):
    span=np.ptp(q,0)
    n=used.shape[0];S=n*grid
    sm=np.pad(np.cumsum(np.cumsum(used,axis=0,dtype='i4'),axis=1,dtype='i4'),((1,0),(1,0)))
    variants=[(1,4),(1,6),(1,8)]if span.max()>460 else [(8,22),(6,18),(4,14),(3,10),(2,8),(1,6)]
    for scale,minimum in variants:
        W,H=np.ceil((np.maximum(scale*span+2,minimum)+2*pad)/grid).astype('i4')
        test=(sm[H:,W:]-sm[:-H,W:]-sm[H:,:-W]+sm[:-H,:-W])==0
        y,x=np.where(test)
        # Coordinate precision is finest close to the UV origin. Test a
        # representative of each range before accepting a larger movement.
        if not len(y):continue
        ranks=np.floor(np.log2(np.maximum(1,np.c_[x+W,y+H]))).astype('i4')
        code=ranks[:,0]*32+ranks[:,1]
        _,chosen=np.unique(code,return_index=True)
        best=None;best_score=1.e10
        for idx in chosen[:12]:
            X=x[idx]*grid;Y=y[idx]*grid
            U=best_coords(q[:,0],X+pad,W*grid-2*pad)
            V=best_coords(q[:,1],Y+pad,H*grid-2*pad)
            for a,u,A in U:
                for b,v,B in V:
                    score=a+b+.06*(1/u+1/v)
                    if score>=best_score:continue
                    z=np.c_[A,B]/S
                    if unsafe(z[None])[0] or np.sign(area2(z[None])[0])!=np.sign(area2(q[None])[0]):continue
                    best=(x[idx],y[idx],z)
                    best_score=score
        if best is None:continue
        i,j,z=best
        used[j:j+H,i:i+W]=True
        return z,[i*grid,j*grid,W*grid,H*grid,pad,0]
    raise ValueError(('not enough space',span))
def optimize(old,stage,results,dest,k,threshold=2.8):
    meshes,full,mask=levels(stage,k,[0,1])
    _,original,marked=levels(old,k,[0,1])
    report=np.load(results/(k.split('/')[1]+'.npz'))
    h=np.flatnonzero(report['delta']>threshold)
    a=report['Q'][h].astype('f8');b=report['T'][h].astype('f8')
    assert len(h)
    S=4096;grid=4
    used=free(np.vstack([full,original]),S,4,grid)
    start=np.vstack([full,full.astype('f2').astype('f8'),original,original.astype('f2').astype('f8')])
    tree=sh.STRtree(sh.polygons(start))
    update=np.zeros_like(a);tiles=np.zeros((len(h),6),'i4')
    for i in np.argsort(-np.ptp(a,axis=1).max(1)):
        pad=6 if np.ptp(a[i],axis=0).max()>.12 else 8
        update[i],tiles[i]=propose(a[i]*S,used,grid,pad)
        X,Y,W,H=tiles[i,:4]
        assert not len(tree.query(sh.box((X-2)/S,(Y-2)/S,(X+W+2)/S,(Y+H+2)/S),predicate='intersects'))
    path=dest/'edits'/k;path.mkdir(parents=True)
    raw=j(stage/'index.json')[k]['base']
    total=0;count=np.zeros(len(a),int);start=0
    for l,(f,tree,v,g,q,dead)in meshes.items():
        u=q.copy()
        prev=original[start:start+len(q)].astype('f4').astype('f8');start+=len(q)
        for i,t in enumerate(a):
            test=(prev[:,0,0]==t[0,0])
            test[test]=(prev[test]==t).all((1,2))
            selected=np.flatnonzero(test)
            assert np.array_equal(q[selected].astype('f4'),np.broadcast_to(b[i],(len(selected),3,2)))
            u[selected]=update[i]
            count[i]+=len(selected)
        sel=(u!=q).any((1,2))
        assert (area2(u)*area2(q)>0).all() and not unsafe(u).any()
        if tangent_data(g) and sel.any():
            xyz=field(g,'Vertices',3)[ids_array(g)][sel];n=normals(g)[sel]
            oldbasis=tangent_basis(xyz,q[sel],n)
            newbasis=tangent_basis(xyz,u[sel],n)
            assert np.max(abs(np.asarray(oldbasis)-np.asarray(newbasis)))<.00002
        if sel.any():
            indexed(g,'LayerElementUV/UV','LayerElementUV/UVIndex',u)
            write(tree,v,path/f.name)
        total+=sel.sum()
    assert count.min()>0
    info=dict(original=a.tolist(),previous=b.tolist(),uv=update.tolist(),slots=tiles.tolist(),occurrences=count.tolist(),
              previous_error=report['delta'][h].tolist(),changes=int(total),samples={})
    w=np.asarray([[i,j,6-i-j]for i in range(7) for j in range(7-i)],float)/6
    for role in ROLES:
        name=raw+'_'+role+'.png'
        f=stage/'staged'/k/name
        src=np.asarray(Image.open(old/'staged'/k/name))
        oldmap=np.asarray(Image.open(f))
        assert src.shape[:2]==(S,S)
        # Only copy the new rectangular footprints. Never overwrite another
        # donor's values, even where the original palette was uniform.
        new=redo(src,a,update,tiles,role)
        img=oldmap.copy()
        for X,Y,W,H,_,_ in tiles:
            img[S-Y-H:S-Y,X:X+W]=new[S-Y-H:S-Y,X:X+W]
        if not np.array_equal(img,oldmap):(path/name).write_bytes(encode_png(f.read_bytes(),img))
        ref=sample(src,(w@a).reshape(-1,2),role)
        def err(image,q):
            e=abs(ref-sample(image,(w@q).reshape(-1,2),role))
            return [round(float(v),6)for v in [e.mean(),np.percentile(e,95),e.max()]]
        info['samples'][role]=dict(previous=err(oldmap,b),current=err(img,update),
                half0=err(oldmap,b.astype('f2').astype('f8')),half1=err(img,update.astype('f2').astype('f8')))
    save(dest/'records'/(k+'.json'),info)
    print('DONE',k,total,max(v['current'][2]for v in info['samples'].values()),flush=True)
if __name__=='__main__':
    for k in sys.argv[5:]:
        try:optimize(*map(Path,sys.argv[1:5]),k)
        except Exception as e:print('ERROR',k,flush=True);traceback.print_exc()
