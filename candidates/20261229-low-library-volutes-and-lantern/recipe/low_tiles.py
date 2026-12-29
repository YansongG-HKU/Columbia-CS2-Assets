"""Retain the shared primary atlas. Reuse only verified clear texels for return stone and precision repairs."""
from microcharts import free,available,gather,bake,audit as chart_compare,unroll,save_png,sample,digest,Image,compact,ROLES,encode
from precision import orient,overlap
from surface import tangent_basis
from low_construct import *
def affected(q):
    a,b=(orient(q.astype(k).astype('f8'))for k in ('f4','f2'))
    return (abs(a)<=2.e-9)|(abs(b)<=2.e-9)|(a*b<=0)
def site(used,S,width):
    seat=available(used,width)
    if not len(seat):raise ValueError(('insufficient free space',width))
    rank=seat.max(1)
    x,y=seat[np.argmin(rank)]
    used[y:y+width//4,x:x+width//4]=True
    return np.array([x*4,y*4,width])
def reserve(source,u,S,old,count):
    assert S==4096
    for pad in [10,8,6,5]:
        field=free(np.vstack([source,u]),S,pad).copy()
        field[:2]=field[-2:]=True;field[:,:2]=field[:,-2:]=True
        try:
            letter=site(field,S,96)
            assert count<=40*40
            w=np.ptp(old,axis=1).max(1)*S
            slots=np.zeros((len(old),3),int)
            for z in (96,64,56,48,40,32,24,16):
                # Use a minimum of 4 pixels of duplicated edge colour.
                need=(np.clip(np.ceil(w*1.2+12),16,56))
                sizes=np.array([16,24,32,40,48,56])
                chosen=sizes[np.searchsorted(sizes,need)]
                assert len(chosen)==92
                chosen[[15,31,41]]=[96,64,64]
                ix=np.flatnonzero(chosen==z)
                if not len(ix):continue
                available_now=available(field,z)
                h=z//4
                rank=np.argsort(available_now.max(1),kind='stable')
                j=0
                for x,y in available_now[rank]:
                    if j>=len(ix):break
                    region=field[y:y+h,x:x+h]
                    if region.any():continue
                    region[:]=True
                    slots[ix[j]]=[x*4,y*4,z];j+=1
                if j<len(ix):raise ValueError(('insufficient space',z,j,len(ix)))
            return pad,letter,slots
        except ValueError as e:
            if pad==5:raise
def plating(uv,letter,S,folder,stem):
    img=np.asarray(Image.open(folder/(stem+'_BaseColor.png')))
    rgb=sample(img,uv,'BaseColor')
    # Derive a local limestone tone for each inscription return from its own front edge.
    ix=np.argsort(rgb[:,:3]@[.21,.72,.07],kind='stable')
    x,y,z=letter
    rows=np.arange(len(ix))
    start=(np.stack([rows%40,rows//40],axis=1)*2+8)
    origin=np.empty_like(start);origin[ix]=start
    corners=np.array([[0.,0.],[2.,0.],[2.,2.],[0.,2.]])
    loc=origin[:,None]+corners
    triangles=((loc+[x,y])/S)[:,[[0,1,2],[0,2,3]]].reshape(-1,3,2)
    assert not affected(triangles).any()and np.array_equal(triangles.astype('f2').astype('f8'),triangles)
    iy,ix=np.mgrid[z-1:-1:-1,0:z]
    near=cKDTree(origin+1.)
    _,k=near.query(np.c_[ix.ravel()+.5,iy.ravel()+.5])
    return triangles,k.reshape(z,z)
def maps(d,src,out,quality=1):
    folder,stem,roots,source,S=gather(d,K)
    batch=[q for x,q,n,g,uq,info in src]
    uq=src[0][4];assert np.array_equal(uq,src[1][4])
    combined=np.vstack(batch)
    bad=affected(combined)
    orig,iv=np.unique(combined[bad],axis=0,return_inverse=True)
    pad,letter,slots=reserve(source,combined,S,orig,len(uq))
    print('tiles',len(orig),pad,letter,Counter(map(int,slots[:,2])),flush=True)
    new=unroll(orig,slots,S)
    # Preserve dU along the original isoparametric direction and put the two
    # short sides on exact FP16 positions at material transitions.
    for i,span in ((15,[80.,62.]),(31,[34.,34.]),(41,[28.,48.])):
        off=slots[i,:2]
        new[i]=((new[i]*S-off-8.)/(slots[i,2]-16)*span+off+6.)/S
    corners,indices=plating(uq,letter,S,folder,stem)
    exclusive=np.vstack([new,corners])
    for k in ('f4','f2'):
        assert overlap(exclusive.astype(k).astype('f8'))['pairs_gt_1e_minus_9']==0
        guard=sh.STRtree(sh.polygons(combined[~bad].astype(k).astype('f8')))
        assert not len(guard.query(sh.polygons(exclusive.astype(k).astype('f8')),predicate='intersects')[0])
    refreshed=combined.copy();refreshed[bad]=new[iv.ravel()]
    assert not affected(refreshed).any()and (orient(refreshed)*orient(combined)>0).all()
    result=[];info=dict(padding=pad,lettering=letter.tolist(),edge_samples=len(uq),repairs=len(iv),slots=slots.tolist(),tiers=[],maps={})
    off=0
    for x,q,n,g,uv,note in src:
        changed=bad[off:off+len(q)]
        q1=refreshed[off:off+len(q)];off+=len(q)
        tv=x[:len(q)][changed];sn=n[:len(q)][changed]
        t0,b0=tangent_basis(tv,q[changed],sn);t1,b1=tangent_basis(tv,q1[changed],sn)
        err=float(max(abs(t0-t1).max(),abs(b0-b1).max()))
        assert err<2.e-5,err
        info['tiers'].append(dict(repaired=int(changed.sum()),delta_tangent=err))
        result.append(np.vstack([q1,corners]))
    dest=out/'edits'/K;dest.mkdir(parents=True,exist_ok=True)
    for role in ROLES:
        f=folder/(stem+'_'+role+'.png')
        data=f.read_bytes();img=np.asarray(Image.open(f))
        assert img.shape[:2]==(S,S)
        tiles=[];positions=[]
        def add_blocks(colors,coords):
            for pixels,(x0,y0) in zip(colors,coords):
                n=len(pixels)
                assert n%4==0
                tiles.extend(pixels.reshape(n//4,4,n//4,4,-1).transpose(0,2,1,3,4).reshape(-1,4,4,pixels.shape[2]))
                positions.extend((int(x0+i),int(y0+j)) for j in range(0,n,4)for i in range(0,n,4))
        for size in sorted(set(slots[:,2])):
            keep=slots[:,2]==size
            colors,coords=bake(orig[keep],new[keep],slots[keep],S,img,role)
            add_blocks(colors,coords)
        x,y,z=map(int,letter)
        col=encode(sample(img,uq,role))[indices]
        add_blocks([col],[[x,S-y-z]])
        assert len(set(positions))==len(positions)
        data,total=save_png(data,tiles,positions,4)
        path=f
        if total:
            path=dest/f.name
            assert not path.exists()
            path.write_bytes(compact(data,quality))
        post=np.asarray(Image.open(path))
        assert np.any(img!=post,axis=-1).sum()==total
        s=chart_compare(orig,new,img,post,role)
        assert np.max(abs(sample(img,uq,role)-sample(post,corners.reshape(-1,6,2).mean(1),role)))<=.51
        print(role,total,path.stat().st_size-f.stat().st_size,'level',round(s['native']['max_level'],2),round(s['half_after']['max_level'],2),flush=True)
        info['maps'][f.name]=dict(modified=total,bytes_delta=path.stat().st_size-f.stat().st_size,before=digest(f),after=digest(path),**s)
    savej(out/'records'/'maps.json',info)
    return result
