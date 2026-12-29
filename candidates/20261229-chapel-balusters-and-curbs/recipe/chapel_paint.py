"""Use the actual middle-level surfaces to transfer all five building maps to the new trim."""
from chapel_shell import *
from scipy.spatial import cKDTree
from scipy.ndimage import minimum_filter1d
class Gutter(Spare):
    def locate(self,w,h):
        # Find the first full gutter without touching any existing chart.
        p=self.pad;u=w+p*2;v=h+p*2
        occ=self.cur
        busy=occ[v:,u:]+occ[:-v,:-u]-occ[:-v,u:]-occ[v:,:-u]
        flat=(busy==0).ravel()
        while flat.any():
            idx=flat.argmax()
            y,x=divmod(int(idx),busy.shape[1])
            if not self.tree.query(sh.box(x-p,y-p,x+u+p,y+v+p),predicate='intersects').size:
                self.bit[y:y+v,x:x+u]=True
                return x+p,y+p
            flat[idx]=False
    def tile(self,options):
        self.cur=np.pad(self.bit.cumsum(0,dtype='i4').cumsum(1,dtype='i4'),((1,0),(1,0)))
        for w,h in options:
            for flip in (True,False):
                W,H=(h,w) if flip else (w,h)
                q=self.locate(W,H)
                if q:return *q,int(W),int(H),flip
        raise ValueError(('no gutter',options))
def shade(a,images,tids,bary,M):
    q=np.einsum('ij,ijk->ik',bary,a.q[tids])
    tx,ty=tangent_basis(a.tri[tids],a.q[tids],flat(a.tri[tids]))
    R=np.stack([tx[:,0],ty[:,0],normal(a.tri[tids])],axis=1)
    result={}
    for role,img in images.items():
        c=sample(img,q,role)
        if role=='Normal':
            n=(c[:,:3]-127.5)/127.5
            n[:,2]=abs(n[:,2])
            local=np.einsum('ij,ijk->ik',n,R)@M.T
            local[:,2]=np.maximum(.25,local[:,2])
            c[:,:3]=127.5*(1.+local/np.linalg.norm(local,axis=1)[:,None])
        result[role]=encode(c)
    return result
class Trim:
    def __init__(self,d,a,used):
        self.m=asset(d,K,1)
        self.charts=Gutter(a,used,1024,guard=4)
        self.images={role:np.asarray(Image.open(texture(self.m,role)))for role in ROLES}
        self.parts={};self.tri=[];self.q=[];self.ids=[]
    def group(self,key,selection):
        t=self.m.tri[selection]
        self.parts[key]=soup(t),np.array(selection)
        return t
    def paint(self,key,part,t,options,kind='wall'):
        x,y,W,H,flip=self.charts.tile(options)
        dim=np.array([W,H])[::-1 if flip else 1]
        pad=self.charts.pad
        n=normal(t)[0]
        assert (normal(t)@n>.99999).all()
        axis=int(abs(n).argmax());ax=np.delete(np.arange(3),axis)
        lo,hi=bounds(t);size=(hi-lo)[ax]
        if size[1]>size[0]:ax=ax[::-1];size=size[::-1]
        # Map the two inner edges of each opening to integer texel boundaries.
        # Half a texel would otherwise expose the backs of the new returns.
        grid=dim.copy();off=np.zeros(2)
        if kind=='ring':
            grid=dim-2*np.ceil(.15*dim/size).astype(int)
            off=(dim-grid)/2
            assert (grid>0).all()
            density=grid/(size-.30)
            anchor=lo[ax]+.15
        else:density=dim/size;anchor=lo[ax]
        q=(t[:,:,ax]-anchor)*density+off
        if flip:q=q[:,:,::-1]
        q=(q+[x,y])/1024.
        assert not unsafe(q).any()
        tx,ty=tangent_basis(t,q,flat(t));M=np.stack([tx[0,0],ty[0,0],n])
        y0,x0=np.mgrid[-pad:H+pad,-pad:W+pad]
        uv=np.c_[x0.ravel(),y0.ravel()]+.5
        if flip:uv=uv[:,::-1]
        p=np.tile(lo,(len(uv),1))
        p[:,ax]=np.clip((uv-off)/density+anchor,lo[ax]+.00005,hi[ax]-.00005)
        mesh,lookup=self.parts[key]
        delta=.56 if kind=='bar' else .012
        f,h,b=mesh.cast(p+delta*n,np.broadcast_to(-n,p.shape))
        valid=(f>=0)&(h<delta*2)
        if kind=='ring':
            inside=((uv>=off)&(uv<off+grid)).all(1)
            assert not valid[inside].any()and valid[~inside].all(),(key,inside.sum(),valid.sum(),(~inside).sum())
        elif kind=='wall':assert valid.all(),(key,part,sum(~valid))
        assert valid.any()
        ids=np.arange(len(f))
        if not valid.all():ids[~valid]=ids[valid][cKDTree(uv[valid]).query(uv[~valid])[1]]
        data=shade(self.m,self.images,lookup[f[ids]],b[ids],M)
        data['BaseColor']=np.column_stack([data['BaseColor'][:,:3],valid.astype('u1')*255])
        if kind=='bar':
            # Evaluate signed distance to the precise projected post silhouette
            # in texels. Make the bilinear 50% contour follow the two edges even
            # when a rod is narrower than three texels.
            spans=self.post_ranges[part]
            dx=np.maximum.reduce([np.minimum(p[:,ax[0]]-a,b-p[:,ax[0]]) for a,b in spans])*density[0]
            assert np.all((dx>=-1.e-5)==valid)
            # The six-texel interval has a measured half-post of 22/15
            # texels. A gradient of 105 gives exact 229/124 coverage bytes
            # at the flanking texel centres. The rest is opaque or empty.
            slope=105. if part<3 else 120.
            data['BaseColor'][:,3]=np.rint(np.clip(127.5+dx*slope,0.,255.)).astype('u1')
        elif kind=='cap':
            # The geometry already follows the U, so no transparency here.
            data['BaseColor'][:,3]=255
        elif kind=='ring' and n[2]<-.99:
            # The bilinear interpolation of three full samples and one empty
            # sample rounds a hole into the underside. Equalise the 50% value
            # at each inner corner. Keep the entire top face and rim solids.
            dist=np.minimum(uv-off,off+grid-uv)
            ij=np.where((abs(dist)==.5).all(1))[0]
            assert len(ij)==16
            data['BaseColor'][ij,3]=np.where((dist[ij]<0.).all(1),252,
                              np.where((dist[ij]<0.).any(1),128,0))
        rec=dict(label=key,x=x-pad,y=y-pad,side=[W,H],pad=pad,empty=int(sum(~valid)),physical_uv=dim.tolist())
        self.charts.entries.append((rec,data))
        self.tri.append(t);self.q.append(q);self.ids.extend([part]*len(t))
        return dim
def make(d,out):
    a=asset(d,K,2)
    drop,proof=retire(a)
    drop.extend(range(152,164));drop.extend(range(452,500))
    used=np.delete(a.q,drop,axis=0)
    z=Trim(d,a,used);m=z.m
    ids=[g for g,ix in m.groups.items() if (m.tri[ix,:,2].min()>10.4499 and m.tri[ix,:,2].max()<11.2001
         and m.tri[ix,:,1].max()<-16.249)]
    bars=z.group('posts',m.group(*ids))
    assert len(ids)==61 and len(bars)==56*28+5*12,(len(ids),len(bars))
    # The two surfaces sample opposite sides of the actual balusters.
    # Keep distinct planes whilst restricting their optical parallax to a fraction of one pixel.
    z.post_ranges={}
    step=.000055
    for i in range(3):
        options=([(6*42,12),(5*42,10),(4*42,9),(4*42,7)] if i==0 else [(114,15),(91,12),(76,10),(61,9)])
        for j,s in enumerate([-1,1]):
            if i==0:t=plate(1,10.45,-9.45,11.20,9.45,-21.70+s*step,s)
            else:t=plate(0,-21.70,10.45,-16.25,11.20,(-9. if i==1 else 9.)+s*step,s)
            ax=1 if not i else 0
            z.post_ranges[1+2*i+j]=[tuple(float(p[1-ax]) for p in b)for g in ids
                 if (b:=bounds(m.tri[m.groups[g]]))[0][ax]<t[0,0,ax]<b[1][ax]]
            size=z.paint('posts',1+2*i+j,t,options,kind='bar')
            if not j:options=[tuple(size.tolist())]
    # Preserve the real U cap including the open area facing the nave.
    src=z.group('cornice',m.groups[5721]);new=cap()
    assert op(m,m.groups[5721],2).symmetric_difference(sh.union_all(sh.polygons(new[:6,:,:2]))).area<.0002
    jobs=[]
    for offset,s in [(0,-1),(6,1)]:
        z.paint('cornice',10,new[offset:offset+6],[(160,50),(128,40),(112,35),(96,30),(80,25),(64,20)],kind='cap')
    for i in range(12,len(new),2):
        t=new[i:i+2]
        jobs.append(('cornice',10,t))
    for i,host in enumerate([13145,13261,13377,13493]):
        x,X,y,Y=rim(i)
        label='rim'+str(i);part=20+i
        src=z.group(label,m.groups[host])
        p=sh.box(x,y,X,Y).difference(sh.box(x+.15,y+.15,X-.15,Y-.15))
        assert op(m,m.groups[host],2).symmetric_difference(p).area<.0005
        for s in [-1,1]:
            t=plate(2,x,y,X,Y,0. if s<0 else .12,s)
            choices=[(int(round((Y-y)*r)),int(round(2.6*r))) for r in (16.,14.,12.,10.,8.,7.,6.,5.)]
            z.paint(label,part,t,choices,'ring')
        walls=np.concatenate([box([x,y,0.],[X,Y,.12])[4:],box([x+.15,y+.15,0.],[X-.15,Y-.15,.12])[4:,::-1]])
        for j in range(0,len(walls),2):jobs.append((label,part,walls[j:j+2]))
    for label,part,t in sorted(jobs,key=lambda g:-np.ptp(g[2],axis=(0,1)).max()):
        L=np.ptp(t,axis=(0,1)).max()
        opts=[(max(6,int(round(L*r))),h)for r,h in [(15,5),(12,4),(10,4),(8,4),(6,3),(4,3),(2,3)]]
        z.paint(label,part,t,opts)
    tri=np.vstack(z.tri);uv=np.vstack(z.q)
    assert len(used)+len(tri)==497
    proof.update(posts=sorted(map(int,ids)),fbx=a.write(out/'edits',drop,tri,uv,flat(tri),sections=z.ids),
                       materials=z.charts.save(out/'edits'))
    savej(out/'records'/K/'porch.json',proof)
    print('new',len(tri),'total',len(used)+len(tri),'charts',len(z.q),
                [c[0]['physical_uv']for c in z.charts.entries[:16]],flush=True)
if __name__=='__main__':make(*map(P,sys.argv[1:3]))
