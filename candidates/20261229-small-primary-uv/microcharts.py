"""Give very small primary UV triangles clean area at both measured precisions.
Allocate only unoccupied space and sample the five original PBR maps. Never copy new artwork.
"""
from uv_sites import *
from precision import orient
from surface import tangent_basis,indexed
from palette import save_png,sample,encode
from png_lossless import compact
from collections import defaultdict
import traceback,os
def pack(old,full,S,pad=10):
    # The UV domain is shared by two body meshes. Treat all previous bounds as occupied.
    used=free(full,S,pad).copy()
    used[:2]=used[-2:]=True;used[:,:2]=used[:,-2:]=True
    span=np.ptp(old,axis=1).max(1)*S
    slots=np.full((len(old),3),-1,int)
    for size in (176,144,112,96,80,64,48,40,32,28,24,20,16):
        ids=np.flatnonzero((slots[:,0]<0)&((span*5+21>=size)|(size<=32)))
        if not len(ids):continue
        ids=ids[np.argsort(-span[ids],kind='stable')].tolist()
        h=size//4;r=available(used,size)
        # Prefer finer fp16 intervals for longer strips.
        if not len(r):continue
        rank=np.argsort(r.max(1),kind='stable')
        for x,y in r[rank]:
            if used[y:y+h,x:x+h].any():continue
            used[y:y+h,x:x+h]=True
            i=ids.pop(0);slots[i]=[x*4,y*4,size]
            if not ids:break
    if np.any(slots[:,0]<0):
        if pad>5:return pack(old,full,S,pad-2)
        raise ValueError(('insufficient space',pad,int(np.sum(slots[:,0]<0))))
    return slots,pad
def unroll(a,slots,S):
    b=np.zeros_like(a)
    for i,(f,(x,y,size)) in enumerate(zip(a,slots)):
        j=np.argsort(f[:,1],kind='stable');lo,other,hi=j
        p=min(8,size//4)
        # V is a positive affine function of old V. The induced U derivative is parallel.
        b[i,:,1]=(f[:,1]-f[lo,1])/(f[hi,1]-f[lo,1])
        b[i,other,0]=1.
        if orient(b[i:i+1])[0]*orient(a[i:i+1])[0]<0:b[i,:,0]=1-b[i,:,0]
        b[i]=([x+p,y+p]+b[i]*(size-2*p))/S
    for kind in ('f2','f4'):
        v=b.astype(kind).astype('f8')
        assert (orient(v)*orient(a)>0).all() and not mask(v).any()
    return b
def bake(a,b,slots,S,img,role):
    # Interpolate native coordinates per texel centre and extend only inside the allocated tile.
    colors=[];coords=[];k=slots[0,2]
    for before,after,(x,y,size) in zip(a,b,slots):
        assert size==k
        yy,xx=np.mgrid[size-1:-1:-1,0:size]
        p=np.c_[x+xx.ravel()+.5,y+yy.ravel()+.5]/S
        jac=np.linalg.solve(after[1:]-after[:1],before[1:]-before[:1])
        src=(p-after[0])@jac+before[0]
        src=np.clip(src,before.min(0)-.48/S,before.max(0)+.48/S)
        col=encode(sample(img,src,role)).reshape(size,size,-1)
        colors.append(col);coords.append((x,S-y-size))
    return np.array(colors),np.array(coords)
def assign(f,t,v,g,q,fresh,path):
    dead=mask(q);ta=np.flatnonzero(dead);keep=~dead
    valq=q.copy();valq[dead]=fresh
    raw=corners(g)[dead];n=normals(g)[dead]
    t0,b0=tangent_basis(raw,q[dead],n);t1,b1=tangent_basis(raw,fresh,n)
    error=float(max(abs(t0-t1).max(),abs(b0-b1).max()))
    assert error<2e-5,error
    assert not mask(valq).any() and (orient(valq)*orient(q)>0).all()
    # Keep the untouched UV pool in its original order.
    set_uv(g,dead,fresh)
    ids=field(g,'LayerElementUV/UVIndex',3);pool=field(g,'LayerElementUV/UV',2)
    used,iv=np.unique(ids,return_inverse=True)
    replace(g,'LayerElementUV/UV',pool[used])
    replace(g,'LayerElementUV/UVIndex',iv)
    assert np.array_equal(map_uv(g),valq)
    dst=path/f.name
    assert not dst.exists()
    write(t,v,dst)
    out,ver=parse_fbx.parse(str(dst));assert ver==v
    same(t,out)
    return dict(before=digest(f),after=digest(dst),size_delta=dst.stat().st_size-f.stat().st_size,faces=ta.tolist(),tangent_error=error)
def audit(old,new,img,post,role):
    W=np.array([[i,j,9-i-j]for i in range(10)for j in range(10-i)])/9
    def obs(q,tex):return sample(tex,(W@q).reshape(-1,2),role)
    ref=obs(old.astype('f4').astype('f8'),img)
    def diff(q,tex):
        d=abs(ref-obs(q,tex)).max(axis=1)
        return dict(max_level=float(d.max()),mean=float(d.mean()),n=len(d),over1=int(sum(d>1.0001)),over3=int(sum(d>3.0001)),over8=int(sum(d>8.0001)))
    return dict(native=diff(new.astype('f4').astype('f8'),post),half_before=diff(old.astype('f2').astype('f8'),img),half_after=diff(new.astype('f2').astype('f8'),post))
def repair(d,k,out,quality):
    dest=out/k;dest.mkdir(parents=True,exist_ok=False)
    folder,stem,meshes,q,S=gather(d,k)
    old,inv=np.unique(q[mask(q)],axis=0,return_inverse=True)
    inv=inv.ravel()
    slots,pad=pack(old,q,S)
    new=unroll(old,slots,S)
    info=dict(size=S,donors=len(old),triangles=len(inv),outer_padding=pad,slots=slots.tolist(),layers={},maps={})
    j=0
    for elem in meshes:
        sel=mask(elem[-1]);count=int(sel.sum())
        if count:
            info['layers'][elem[0].name]=assign(*elem,new[inv[j:j+count]],dest)
            j+=count
    assert j==len(inv)
    print('unfolded',k,len(inv),len(old),'padding',pad,flush=True)
    for role in ROLES:
        f=folder/(stem+'_'+role+'.png')
        data=f.read_bytes();before=data
        img=np.asarray(Image.open(f))
        assert img.shape[:2]==(S,S)
        total=0
        for t in sorted(set(slots[:,2])):
            use=slots[:,2]==t
            colors,coords=bake(old[use],new[use],slots[use],S,img,role)
            data,count=save_png(data,colors,coords,int(t))
            total+=count
        if total:
            postfile=dest/f.name
            data=compact(data,quality)
            postfile.write_bytes(data)
        else:postfile=f
        post=np.asarray(Image.open(postfile))
        assert np.any(img!=post,axis=-1).sum()==total
        stats=audit(old,new,img,post,role)
        info['maps'][f.name]=dict(prior=digest(f),result=digest(postfile),pixels=total,bytes_delta=len(data)-len(before),**stats)
        print(k,role,total,len(data)-len(before),*[round(stats[t]['max_level'],3)for t in stats],flush=True)
    path=out/'records'/(k+'.json')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x')as f:json.dump(info,f,indent=1);f.write('\n')
def main(d,out,keys,quality=2):
    for k in keys:
        try:repair(d,k,out,quality)
        except Exception as e:
            print('FAILED',k,repr(e),flush=True);traceback.print_exc()
            if not os.getenv('CONTINUE_RESEARCH'):raise
if __name__=='__main__':
    d,out=map(P,sys.argv[1:3]);keys=sys.argv[3:]or survey(d)
    main(d,out,keys,int(os.getenv('EFFORT','2')))
