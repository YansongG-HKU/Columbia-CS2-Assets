"""Reserve the secondary donor patches on dense atlases, avoiding both precision footprints."""
from primary_local import *
from PIL import ImageDraw
from scipy.ndimage import maximum_filter
import shapely as sh
def free(q,S,room,grid):
    # A raster search followed by exact polygon verification.
    b=np.concatenate([q,q.astype('f2').astype('f8')])
    n=S//grid
    im=Image.new('1',(n,n));draw=ImageDraw.Draw(im)
    for k in np.unique(np.floor(b*S/grid).astype('i4').reshape(-1,6),axis=0):
        draw.polygon(k.tolist(),fill=1)
    u=maximum_filter(np.asarray(im),size=2*(math.ceil(room/grid)+1)+1)
    u[:2]=u[-2:]=True;u[:,:2]=u[:,-2:]=True
    return u
def cover(q,unique,S,ratio,pad,room,grid):
    used=free(q,S,room,grid)
    span=np.ptp(unique,axis=1)*S
    limit=np.array([4,6,8,10,12,16,20,24,32,48,64,96,128,160,192,240,288,352,432,512,640,752])
    long_axis=span.max(1)
    shear=(span.min(1)>6)&(np.abs(area2(unique))*S*S<.35*np.prod(span,axis=1))&(span[:,1]>=span[:,0]*.35)
    span[shear,0]=4.;span[shear,1]=long_axis[shear]
    live=limit[np.searchsorted(limit,np.minimum(span*ratio,limit[-1]))]
    boxes=(live+pad*2+grid-1)//grid
    starts=np.full_like(boxes,-1)
    ys=sorted(set(map(tuple,boxes.tolist())),key=lambda b:(-max(b),-np.prod(b),b))
    if np.prod(boxes,axis=1).sum()>(~used).sum():return
    for W,H in ys:
        ids=np.flatnonzero((boxes[:,0]==W)&(boxes[:,1]==H))
        sm=np.pad(np.cumsum(np.cumsum(used,axis=0,dtype='i4'),axis=1,dtype='i4'),((1,0),(1,0)))
        y0,x0=np.where((sm[H:,W:]-sm[:-H,W:]-sm[H:,:-W]+sm[:-H,:-W])==0)
        if len(y0)<len(ids):return
        n=0
        for y,x in zip(y0,x0):
            if used[y:y+H,x:x+W].any():continue
            starts[ids[n]]=[x*grid,y*grid];used[y:y+H,x:x+W]=True;n+=1
            if n==len(ids):break
        if n<len(ids):return
    assert (starts>=0).all()
    b=np.concatenate([q,q.astype('f2').astype('f8')])
    target=sh.box(*(np.c_[starts-room,starts+boxes*grid+room]/S).T)
    hits=sh.STRtree(sh.polygons(b)).query(target,predicate='intersects')
    if hits.size:
        print('collision',hits.shape,flush=True)
        return
    print('placed',ratio,pad,room,len(unique),round(float(used.mean()),4),flush=True)
    return np.column_stack([starts,boxes*grid,np.full(len(unique),pad),shear])
def assign(k,q,w,a,v,risk,S):
    b=np.unique(np.concatenate([q[~w],v[~risk],a]),axis=0)
    if 'LowMemorial' in k:return layout(b,a[risk],S)
    for ratio,pad,room,grid in [(1.65,5,6,2),(1.23,4,4,2),(1.17,4,3,1),(1.07,4,2,1),(.95,4,2,1),(1.,3,2,1)]:
        s=cover(b,a[risk],S,ratio,pad,room,grid)
        if s is not None:return s
    raise ValueError(('space',k,int(risk.sum())))
def setup(root,k,dest,ref):
    k='Columbia/'+k
    m,q,w=levels(root,k,[0,1])
    d=np.load(ref/(k.split('/')[1]+'.npz'));S=int(d['S'])
    v=d['v'];a=d['orig'];stats=d['stats'];valid=d['valid'];risk=d['risk']
    # St Paul's long donors traverse much of the image on five tiny
    # middle-tier spandrel faces. Avoid downsampling them into short tiles.
    long=np.ptp(a,axis=1).max(1)*S>180.
    if 'StPaulsChapel'in k:
        assert np.all(valid[long]) and stats[long,:,2].max()<1.15
        risk[long]=False
    print(k,int(risk.sum()),int((~valid).sum()),flush=True)
    assert valid[~risk].all()
    s=assign(k,q,w,a,v,risk,S)
    b=v.copy();b[risk]=unfold(a[risk],s,S)
    assert not unsafe(b).any() and (area2(b)*area2(a)>0).all()
    np.savez_compressed(dest/(k.split('/')[1]+'.npz'),old=a,new=b,slots=s,risk=risk,S=S)
if __name__=='__main__':
    root,dest=map(Path,sys.argv[1:3]);dest.mkdir(exist_ok=True)
    for key in sys.argv[3:]:
        try:setup(root,key,dest,Path('shiftCol02'if 'LowMemorial'in key else 'shiftCol03'))
        except Exception as e:
            import traceback
            traceback.print_exc()
