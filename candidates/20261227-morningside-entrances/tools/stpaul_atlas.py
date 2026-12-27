"""Bake the verified near/mid chapel into a single 1K distant surface. Reuse same-size window charts."""
import shutil
from mid_surface import *
from stpaul_base import K
class Chapel(Transfer):
    clip=True
    def shading(self):
        # Preserve flat masonry faces and continuous dome/apse normals.
        for layer,cy in [('dome',-.95),('apse',15.35),('columns',-20.95)]:
            ix=np.where((self.names==layer)&(abs(self.body.n[:,2])<.995))[0]
            p=self.body.tri[ix].copy()
            p[:,:,1]-=cy
            if layer=='columns':
                x=np.array([-5.2,-1.75,1.75,5.2]);p[:,:,0]-=x[np.argmin(abs(p[:,:,0,None]-x),axis=2)]
            r=np.linalg.norm(p[:,:,:2],axis=2)
            if layer=='dome':
                dz=np.interp(p[:,:,2],[19.355,23.26,24.20,26.10,27.644,28.40,28.874,31.474,33.065],[0.,0.,.38,.786,.944,.977,0.,0.,1.])
                side=np.max(p[:,:,2],1)<=23.27
                hood=(p[:,:,2].min(1)>=31.47)
                dz[side]=0.
                eave=(p[:,:,2].max(1)<24.201)&(p[:,:,2].min(1)>23.2)
                dz[eave]=-.24
                dz[hood]=np.interp(p[hood,:,2],[31.474,33.065],[.54,.998])
                neck=(p[:,:,2].min(1)>=28.395)&(p[:,:,2].max(1)<28.88)
                dz[neck]=.28
            elif layer=='apse':
                dz=np.interp(p[:,:,2],[0.,12.,13.12,14.66,15.465],[0.,0.,.42,.87,.999])
                dz[p[:,:,2].max(1)<13.121]=0.
            else:dz=np.zeros_like(r)
            xy=unit(p[:,:,:2])*np.sqrt(np.maximum(0,1-dz*dz))[:,:,None]
            normals=unit(np.concatenate([xy,dz[:,:,None]],axis=2))
            dots=(normals*self.body.n[ix,None,:]).sum(2)
            self.smooth[ix[dots.min(1)>.36]]=normals[dots.min(1)>.36]
    def project(self):
        self.shading()
        p,n=self.pos,self.normal;x,y,z=p.T
        names=self.part
        for name,axis,r,top in [('apse',15.35,6.7,12.),('dome',-.95,8.65,24.2)]:
            mask=(names==name)&(n[:,2]>-.02)
            center=np.c_[np.zeros(len(p)),np.full(len(p),axis),z]
            side=mask&(z<=top)
            direction=unit(p[side]-center[side])
            self.trace(side,center[side],direction,r,2.7,.015,1)
            crown=mask&(z>top)
            if name=='dome':
                small=crown&(z>=28.52)&(z<31.475)
                direction=unit(p[small]-center[small])
                self.trace(small,center[small],direction,2.25,1.21,.01,3)
                crown&=~small
            up=np.array([0.,0.,1.])
            self.trace(crown,p[crown],up,.7,2.25,.02,1)
            strip=crown&((z<28.58) if name=='dome' else (y>=15.35))
            direction=unit(p[strip]-center[strip])
            self.trace(strip,center[strip],direction,r,9.,.005,0)
        mask=(names=='columns')&(abs(n[:,2])<.1)
        p0=p[mask].copy();p0[:,1]=-20.95
        xs=np.array([-5.2,-1.75,1.75,5.2])
        p0[:,0]=xs[np.argmin(abs(p0[:,0,None]-xs),axis=1)]
        self.trace(mask,p0,p[mask]-p0,.7,.57,.05,2)
        # Trim and applied ornaments come from the frontmost actual middle-tier surface.
        tag=np.isin(names,['west','west_pediment','arms','east','beam','nave','piers'])
        mask=tag&(abs(n[:,2])<.2)
        self.trace(mask,p[mask],n[mask],.57,1.22,.01,1)
        mask=tag&(n[:,2]>.55)
        self.trace(mask,p[mask],np.array([0.,0.,1.]),.55,1.75,.05,1)
        mask=(names=='stairs')
        self.trace(mask,p[mask],n[mask],.139,.33,.05,1)
        mask=(names=='paths')
        self.trace(mask,p[mask],n[mask],.08,.28,.05,1)
        # Capture the four low rectangular rim footprints and the three balustrades independently.
        self.opaque=np.ones(len(p),bool)
        for group in ('paths','balustrade'):
            i=np.where(names==group)[0]
            a=p[i].copy();v=n[i].copy()
            if group=='paths':
                h=abs(v[:,2])>.99
                v[h]=[0.,0.,1.];a[h,2]=.12;maxd=.26
            else:maxd=.96
            start=.13
            j,dist,w=self.mid.cast(a+v*start,-v)
            ok=(j>=0)&(dist<maxd)
            if group=='balustrade':
                ok&=(v[:,1]<.999)&(v[:,2]>-.999)
                back=a-v*(np.minimum(dist,3.)-start)[:,None]
                ok&=(back[:,2]>10.452)&(back[:,1]<-16.251)
            self.idx[i[ok]]=j[ok];self.b[i[ok]]=w[ok];self.priority[i[ok]]=4
            self.opaque[i[~ok]]=False
            self.cfg[group+'_clip']=dict(texels=len(i),visible=int(ok.sum()))
        super().project()
    def touch(self,role,vals):
        if role=='BaseColor':
            # Restore low-relief shading only where an actual middle-tier projection
            # features a sloping moulding or a recess instead of a flat patch.
            p=self.pos;n=self.normal
            x,y,z=p.T
            detail=(self.part=='west')&(z>14.3)&(n[:,1]<-.99)
            detail|=(self.part=='arms')&(z>13.8)&(abs(n[:,0])>.98)
            detail|=(self.part=='beam')&(n[:,1]<-.98)
            detail|=(self.part=='dome')&(z>19.7)&(z<23.83)
            w=blend3(self.mid.tri[self.idx[detail]],self.b[detail])
            f=self.mid.n[self.idx[detail]]
            radius=.34
            impact=np.zeros(len(w))
            x0=unit(np.cross(f,np.eye(3)[np.argmin(abs(f),axis=1)]));y0=np.cross(f,x0)
            for theta in np.arange(12)*2*np.pi/12.:
                direction=unit(.45*f+np.cos(theta)*x0+np.sin(theta)*y0)
                hit,d,_=self.mid.cast(w+f*.005,direction)
                impact+=np.maximum(0.,1-d/radius)
            factor=(1-impact/22.)*(1.-.24*(1.-np.clip((f*n[detail]).sum(1),0.,1.)))
            vals[detail,:3]=encode(vals[detail,:3]*factor[:,None])
            self.cfg['moulding_shadows']=int(np.sum(factor<.98))
            vals[:,3]=self.opaque.astype('u1')*255
            # Empty texels have a nearest edge colour, avoiding dark borders after filtering.
            for g in ('paths','balustrade'):
                choose=self.part==g
                live=np.where(choose&self.opaque)[0];drop=choose&~self.opaque
                if drop.any():
                    vals[drop,:3]=vals[live[cKDTree(self.pos[live]).query(self.pos[drop])[1]],:3]
        if role=='Normal':
            # The base texture carries tiny quarry relief. Do not transfer the old stair, roof or lantern geometry into this channel.
            extreme=vals[:,2]<176
            vals[extreme,:3]=[128,128,255]
def main(root,geo,ed,dest):
    tr=Chapel(root,geo,dest,K)
    for f in (ed/'edits'/K).iterdir():
        assert not (tr.output/f.name).exists();shutil.copyfile(f,tr.output/f.name)
    tr.unwrap();tr.project();tr.export()
    tr.cfg['win']=project_panes(root,dest,K)
    tr.report()
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
