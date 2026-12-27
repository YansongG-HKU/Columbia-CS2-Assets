"""Repack only the opaque Avery surfaces. Preserve the two independent 2K albedos and all shared constant maps."""
from bake_far import *
from fbx_helpers import parse_fbx,node,write
from avery_courses import K
from components import components
from anchor_faces import fbx
from chart import assign
from collections import Counter
from PIL import Image
from scipy.ndimage import distance_transform_edt
def counts(q,S):
    i=texels(q,S)
    return np.bincount(i[i>=0],minlength=len(q))
def palette(m,arr):
    # The old palette includes fully blank gutters and components so small that no centre ever fell on them.
    # Sample other members of the same assembly or corresponding full-size material in the other tier.
    uv=m.uv.mean(1)
    y,x=(uv*2048).astype(int).T[::-1]
    centre=arr[2047-y,x,:3]
    dst=np.zeros_like(centre)
    stone=(204,198,180);metal=(96,100,96);green=(116,147,135);tint=(74,88,92)
    colours=[stone,metal,green,tint]
    for col in colours:assert (centre==col).all(1).any()
    marked=np.zeros(len(uv),'bool');groups={}
    for g in components(m.p,m.t,.0001):
        v=m.tri[g];a,b=v.min((0,1)),v.max((0,1))
        c=Counter(map(tuple,centre[g].tolist()))
        # Preserve the original dark window backing, all significant brick/mortar variation, roof cap & glass.
        if (b[0]-a[0]>40 and b[2]-a[2]>12) or (len(g)==20 and b[1]>14):
            marked[g]=True;continue
        if len(g)==17 and np.ptp(v,axis=(0,1)).min()<.0001:
            dst[g]=tint;continue
        if len(g)==32 and np.ptp(v,axis=(0,1)).min()<.0001 and a[1]<-7:
            dst[g]=stone;continue
        if len(g)==28 and a[1]<-7.8 and abs(a[2]-8.04916)<.001:
            dst[g]=stone;continue
        if a[1]<-10.30 and b[2]<4.9 and b[2]>2.7:
            dst[g]=metal;continue
        if a[1]>10.5 and (b[0]<-4.4 or a[0]>4.8) and b[2]<1.8:
            dst[g]=metal;continue
        if b[1]<-10.46 and a[2]>15.3 and b[2]<15.96:
            dst[g]=metal;continue
        if a[1]>9.93 and b[2]<4.1 and a[0]>=-3 and b[0]<3.52 and len(g)>20:
            dst[g]=stone;continue
        if c[stone]+c[metal]+c[tint]+c[green]+c[(0,0,0)]==len(g):
            if c[(0,0,0)]==len(g):raise ValueError(('Missing component palette', min(g),a.flatten(),b.flatten()))
            dst[g]=max(colours,key=lambda col:c[col])
        else:
            # Keep non-uniform surfaces by source UV lookup. Only a solid section dominated by
            # its own donor colour can bypass the original mixture.
            best=max(colours,key=lambda col:c[col])
            if c[best]>.5*len(g):dst[g]=best
            else:marked[g]=True
    return dst,marked,centre
def apply(root,dest,l):
    src,m=fbx(root,K,l)
    dst=dest/'edits'/K;dst.mkdir(exist_ok=True,parents=True)
    for tag in ['Normal','ControlMask','MaskMap','Emissive']:
        im=np.asarray(Image.open(src.parent/(src.stem.split('_LOD')[0]+'_'+tag+'.png')))
        assert (im.min((0,1))==im.max((0,1))).all()
    fn=src.with_name(src.stem+'_BaseColor.png');arr=np.asarray(Image.open(fn));S=2048
    assert arr.shape==(S,S,3)
    dstcolor,marked,col=palette(m,arr)
    old_count=counts(m.uv,S)
    q,atlas=compact(m.p,m.t,S,5)
    q=q.astype('f2').astype('f8')
    q,moved=reserve_gaps(q,S)
    q=q.astype('f2').astype('f8')
    check=measure(q)
    assert not check['small'] and not check['intersections'],check
    tiled=texels(q,S);hit=tiled>=0
    live=tiled[hit]
    hist=np.bincount(live,minlength=len(q))
    assert hist.min()>0,(hist==0).sum()
    y,x=np.where(hit);pick=marked[live]
    face=live[pick]
    w=bary(q[face],np.c_[x[pick]+.5,S-y[pick]-.5]/S)
    uv=m.sample(face,w)
    out=dstcolor[live].copy()
    # Remove the empty black gutters before filtering the nonuniform brick and glass regions.
    blank=arr.max(2)==0
    a,b=distance_transform_edt(blank,return_distances=False,return_indices=True)
    padded=arr[a,b]
    for chunk in np.array_split(np.arange(len(uv)),10):
        out[np.flatnonzero(pick)[chunk]]=encode(sample(padded,uv[chunk],'BaseColor'))
    assert not np.any(out.max(1)==0)
    livepx=np.zeros_like(arr);livepx[hit]=out
    a,b=distance_transform_edt(~hit,return_distances=False,return_indices=True)
    livepx=livepx[a,b]
    assert livepx.max(2).min()>0
    result=dst/fn.name
    Image.fromarray(livepx).save(result,compress_level=9)
    tree,version=parse_fbx.parse(str(src))
    g=node(tree,'Objects/Geometry')
    frame=assign(g,np.ones(len(q),bool),q)
    write(tree,version,dst/src.name)
    rec=dict(triangles=len(q),bounds=[float(q.min()),float(q.max())],exact_half=check,
           min_centres=int(hist.min()),input_no_centres=int((old_count==0).sum()),
           input_black_centre=int((col.max(1)==0).sum()),input_black_area_m2=round(float(m.area[col.max(1)==0].sum()),5),
           input_small_area_uv=int((abs(area2(m.uv.astype(float)))<=2.e-9).sum()),reprojected=int(marked.sum()),
           palette_groups=Counter(str(tuple(c)) for c in dstcolor[~marked].tolist()),fresh_tiles=int(moved),
           basis=frame,atlas=atlas,albedo_bytes=result.stat().st_size,albedo_sha=digest(result))
    print(l,len(q),rec['min_centres'],rec['input_no_centres'],rec['albedo_bytes'],flush=True)
    return rec
if __name__=='__main__':
    root,dest=map(Path,sys.argv[1:])
    save(dest/'records'/(K+'-atlas.json'),[apply(root,dest,i) for i in [0,1]])
