"""Planar UV additions exclusively in verified unused areas of the actual shared PNG atlases."""
import numpy as np
from pathlib import Path
from scipy.ndimage import distance_transform_edt
from PIL import Image
from uv_study import footprint,ROLES
from palette import sample,encode,save_png
from review import j,save
from fbx_helpers import digest
from glass_metrics import measure
from chart import area2
from rays import Mesh,unit
from bake_far import texels,recolor,framing
from surface import flat
class Layout:
    def __init__(self,assets,step=16,clearance=10):
        self.base=assets[0]
        self.stem=self.base.stem if self.base.level==2 else self.base.base
        self.S=Image.open(self.base.f.parent/(self.stem+'_BaseColor.png')).width
        self.used=footprint(np.concatenate([a.q for a in assets]),self.S,step,clearance)
        self.used[:1]=self.used[-1:]=self.used[:,:1]=self.used[:,-1:]=True
        self.step=step
        self.chart=[]
        self.clearance=clearance
    def block(self,requested):
        for size in range(requested,self.step,-self.step):
            d=size//self.step
            q=self.used.astype(int)
            integ=np.pad(q.cumsum(0).cumsum(1),((1,0),(1,0)))
            y,x=np.where(integ[d:,d:]-integ[d:,:-d]-integ[:-d,d:]+integ[:-d,:-d]==0)
            if len(x):
                i=(x+y).argmin();x=int(x[i]);y=int(y[i])
                self.used[y:y+d,x:x+d]=True
                return size,x*self.step,y*self.step
        raise ValueError('no free rectangle')
    def uv(self,tri,dim,margin=7):
        # A constant-plane projection with a right-handed tangent basis.
        n=flat(tri)[:,0].mean(0);n/=np.linalg.norm(n)
        assert np.min(flat(tri)[:,0]@n)>.999,(n,tri[0])
        x=np.array([1.,0.,0.]) if abs(n[2])>.95 else np.cross([0.,0.,1.],n)
        x=x-n*(x@n);x/=np.linalg.norm(x);y=np.cross(n,x)
        pos=tri@np.stack((x,y),1)
        lo=pos.min((0,1));hi=pos.max((0,1))
        a=(pos-lo)/(hi-lo)
        side,u,v=self.block(dim)
        assert side>=32
        pix=a*(side-margin*2)+margin
        atlas=(pix+np.array([u,v]))/self.S
        self.chart.append(dict(side=side,xy=(u,self.S-v-side),extent=(hi-lo).round(4).tolist(),normalized=pix/side))
        return atlas.astype('f4').astype('f8')
    def texture(self,assign,dst):
        coords={};used=[]
        for g,(tri,source,normals,choice) in zip(self.chart,assign,strict=True):
            s=g['side'];q=g.pop('normalized')
            f=texels(q,s)
            ix=np.bincount(f[f>=0],minlength=len(tri))
            assert np.min(ix)>0,('Missing pixels',s,ix)
            hit=f>=0
            pix=f[hit]
            row,col=np.where(hit);xy=np.c_[(col+.5)/s,1.-(row+.5)/s]
            c=q[pix];a=((xy-c[:,0])[:,None,:]@np.linalg.inv(c[:,1:]-c[:,:1]))[:,0]
            w=np.c_[1-a.sum(1),a]
            P=np.einsum('ni,nij->nj',w,tri[pix])
            p=tri.reshape(-1,3);t=np.arange(len(p)).reshape(-1,3)
            local=Mesh(p,t,q)
            if isinstance(choice,int):
                ids=np.full(len(P),choice,int)
                # Capture a surface patch entirely within the source swatch.
                bary=np.c_[xy*.32+.14,np.zeros(len(xy))]
                bary[:,2]=1.-bary[:,:2].sum(1)
                assert np.min(bary)>.05
            else:
                # Orthogonal projection exclusively onto the owning flat deck.
                body=Mesh(source.p,source.t[choice])
                P[:,2]+=5
                ids,_,bary=body.cast(P,np.tile([0.,0.,-1.],(len(P),1)))
                assert (ids>=0).all()
                ids=choice[ids]
            uv=source.sample(ids,bary)
            frames=framing(source,source.uv,ids,bary,normals),framing(local,q,pix,w,flat(tri))
            pos=distance_transform_edt(~hit,return_distances=False,return_indices=True)
            coords.setdefault(s,[]).append((g['xy'],hit,pos,uv,frames))
            g['min_texel_centers']=int(ix.min());used.append(int(ix.sum()))
        record={}
        for role in ROLES:
            name=self.stem+'_'+role+'.png';src=self.base.f.parent/name
            org=src.read_bytes();img=np.asarray(Image.open(src));raw=org
            count=0
            for dim,items in coords.items():
                slots=[];patches=[]
                for xy,m,pos,uv,frames in items:
                    colors=recolor(role,img,uv,frames)
                    patch=np.zeros((dim,dim,img.shape[2]),'u1')
                    patch[m]=colors
                    slots.append(xy);patches.append(patch[pos[0],pos[1]])
                equal=all(np.array_equal(image,img[y:y+dim,x:x+dim]) for image,(x,y) in zip(patches,slots))
                if equal:continue
                raw,amt=save_png(raw,patches,slots,dim);count+=amt
            final=dst/name
            if raw!=org:
                dst.mkdir(exist_ok=True,parents=True);final.write_bytes(raw)
            else:final=src
            record[role]=dict(changed_pixels=count,delta_bytes=len(raw)-len(org),source_sha=digest(src),final_sha=digest(final))
        return dict(images=record,charts=self.chart,side=self.S,gap_from_original_pixels=self.clearance)
