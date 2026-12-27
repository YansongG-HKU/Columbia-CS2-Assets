"""Match the east apse's already-authored distant copper tone on the shared upper tiers without touching any other roof."""
import numpy as np
from pathlib import Path
from PIL import Image
import sys
from scipy.ndimage import binary_dilation,distance_transform_edt
from texture_finish import encode_png
from bake_far import texels
from stpaul_base import K,save,j,fbx
from components import components
from fbx_helpers import digest
def east(m,i):
    g=next(g for g in components(m.p,m.t,.0001)if g[0]==i)
    return g[m.n[g,2]>.01]
def proof(root,out):
    stem=j(root/'index.json')[K]['base']
    image=root/'staged'/K/(stem+'_BaseColor.png');old=np.asarray(Image.open(image))
    lower=np.asarray(Image.open(image.with_name(stem+'_LOD2_BaseColor.png')))
    c=fbx(root,K,2)[1]
    L=east(c,35);d=c.tri[L].mean(1)[:,1]>15.36
    uv=c.uv[L[d]].mean(1)
    px=(uv*[len(lower),-len(lower)]+[0,len(lower)]).astype(int)
    ref=lower[px[:,1],px[:,0]]
    target=np.median(ref,axis=0).round().astype(int)
    assert target[0]<target[1]<target[2] and 80<=target[0]<=92
    controls=[];tested=[]
    for l in [0,1]:
        m=fbx(root,K,l)[1];take=east(m,174)
        assert len(take)==234
        portion=m.uv[take];tested.append(portion)
        controls.append(texels(np.delete(m.uv,take,0),len(old))>=0)
    assert np.array_equal(*tested)
    mask=texels(tested[0],len(old))>=0
    others=controls[0]|controls[1]
    patch=binary_dilation(mask,iterations=5)
    assert not np.any(patch&others)
    # Keep the original shading differences on the tile-coloured part. Extend only into its own gutter.
    arr=old[mask].astype(int)
    base=np.median(arr,axis=0).astype(int)
    assert np.max(abs(arr[:,0]-arr[:,1]+4))==0
    outpixels=old.copy()
    inside=(arr-base+target).clip(0,255).astype('u1')
    outpixels[mask]=inside
    close=patch&~mask
    # Authored gutters repeat the colour of the nearest sampled roof.
    a,b=np.where(patch)
    pu,pv=np.where(mask)
    from scipy.spatial import cKDTree
    _,ii=cKDTree(np.c_[pu,pv]).query(np.c_[a,b])
    outpixels[a,b]=inside[ii]
    assert np.array_equal(outpixels[others],old[others])
    f=out/'edits'/K/image.name;f.parent.mkdir(parents=True,exist_ok=True)
    raw=encode_png(image.read_bytes(),outpixels);f.write_bytes(raw)
    assert np.array_equal(outpixels,np.asarray(Image.open(f)))
    save(out/'records/Columbia/apse.json',dict(before_sha=digest(image),sha=digest(f),size_change=len(raw)-image.stat().st_size,
         median_original_rgb=base.tolist(),median_existing_far_rgb=target.tolist(),prior_dark_samples=len(ref),
         faces_per_tier=len(take),covered_centers=int(mask.sum()),with_gutters=int(patch.sum()),other_covered=int((others&patch).sum())))
    print(base,target,len(raw)-image.stat().st_size,int(patch.sum()))
if __name__=='__main__':proof(*map(Path,sys.argv[1:]))
