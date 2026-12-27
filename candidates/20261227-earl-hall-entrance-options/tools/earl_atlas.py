"""Project Earl Hall stone, the drum and the copper roof onto matching measured sections."""
from morningside_transfer import apply
from mid_surface import *
from panelatlas import Tiles
from types import SimpleNamespace
K='Columbia/EarlHall'
class Earl(Transfer):
    def customatlas(self):
        body=SimpleNamespace(m={k:(k,self.body.tri[self.names==k]) for k in dict.fromkeys(self.names)})
        def density(c):
            if c.key in ['wall','portico']:return 1.6
            if c.key in ['lamp','border','spike']:return .86
            if c.key in ['drum','column','lantern','gable']:return 1.29
            if c.key in ['steps','base']:return .94
            return 1.01
        t=Tiles([body],self.s,self.pad,4,density)
        return t.q,t.stat
    def project(self):
        p,n=self.pos,self.normal
        long='cheek' in self.names
        dy=3. if long else 0.
        level=(lambda z:3.366+(z-1.6)*31.45/31.8) if long else (lambda z:z)
        self.shoe=4.08 if long else 0.
        # Project the drum from a radial direction to keep the narrow piers.
        for role,o,d in [('wall',.48,.82),('base',.19,.39),('portico',.23,.47),('gable',.05,.30),('roof',.24,.73),
                         ('column',.38,.71),('lamp',.29,.62),('cheek',.088,.202),('steps',.055,.114),('border',.05,.12)]:
            sel=self.part==role
            if not sel.any():continue
            if role=='column':
                sel&=abs(n[:,2])<.9
                pos=p[sel]
                vec=pos-np.array([0.,-16.1+dy,0.]);vec[:,0]-=np.clip(np.round((vec[:,0]-1.4)/2.8)*2.8+1.4,-4.2,4.2)
                vec[:,2]=0.;self.trace(sel,pos,unit(vec),o,d,.035,3)
                continue
            self.trace(sel,p[sel],n[sel],o,d,.03,2)
        for role in ('drum','dome','lantern','spike'):
            sel=self.part==role
            q=p[sel]-[0.,3.45+dy,level(22.42) if role=="dome" else 0.]
            if role!="dome":q[:,2]=0.
            self.trace(sel,p[sel],unit(q),.64,1.12,.02,3)
        for name in ['column','drum','dome','lantern']:
            ii=np.flatnonzero((self.names==name)&(abs(self.body.n[:,2])<(.99 if name=='dome' else .23)))
            t=self.body.tri[ii].copy()
            if name=='column':
                t[:,:,0]-=np.clip(np.round((t[:,:,0]-1.4)/2.8)*2.8+1.4,-4.2,4.2)
                t[:,:,1]+=16.1-dy
            else:t[:,:,1]-=3.45+dy
            if name=='dome':t[:,:,2]-=level(22.42)
            else:t[:,:,2]=0.
            self.smooth[ii]=unit(t)
        # Transfer each copper pitch in its own local frame, clamped to the
        # source slope. This excludes projecting stone trim and the drum.
        for axis in (0,1):
            for sign in (-1,1):
                sel=(self.part=='roof')&(n[:,2]>.8)&(n[:,axis]*sign>.23)
                donors=np.flatnonzero((self.mid.n[:,2]>.8)&(self.mid.n[:,axis]*sign>.23)&
                    (self.mid.tri[:,:,2].min(1)>level(15.53))&(self.mid.tri[:,:,2].min(1)<level(15.55))&
                    (np.ptp(self.mid.tri[:,:,1-axis],axis=1)>15.))
                assert len(donors)==2,donors
                a=p[sel].copy()
                v=self.mid.tri[donors]
                low=v.min((0,1))[:2];high=v.max((0,1))[:2]
                a[:,:2]=np.clip(a[:,:2],low+.028,high-.028)
                q=Mesh(v.reshape(-1,3),np.arange(6).reshape(-1,3))
                h,_,b=q.cast(a+[0.,0.,1.],np.broadcast_to([0.,0.,-1.],a.shape))
                assert min(h)>=0
                self.idx[sel]=donors[h];self.b[sel]=b;self.priority[sel]=5
        super().project()
    def touch(self,role,v):
        if role=='Normal':
            v[np.isin(self.part,['wall','drum','dome','column','lantern','border','lamp']),:3]=[128,128,255]
        if role=='BaseColor':
            sel=np.isin(self.part,['wall','portico','column','drum','base','lantern'])
            p=blend3(self.mid.tri[self.idx[sel]],self.b[sel]);f=self.mid.n[self.idx[sel]]
            x=unit(np.cross(f,np.eye(3)[np.argmin(abs(f),axis=1)]));y=np.cross(f,x)
            shade=np.zeros(len(p))
            for a in np.arange(10)*2*np.pi/10:
                ray=unit(.53*f+np.cos(a)*x+np.sin(a)*y)
                h,d,_=self.mid.cast(p+.003*f,ray)
                shade+=np.maximum(0.,1.-d/.44)
            v[sel,:3]=encode(v[sel,:3]*(1-shade/25)[:,None])
            # At LOD2 the torch heads are opaque approximations.
            lamp=self.part=='lamp'
            v[lamp,:3]=[57,63,59]
            v[lamp&(self.pos[:,2]>=3.00+self.shoe)&(self.pos[:,2]<3.50+self.shoe),:3]=[125,162,168]
if __name__=='__main__':
    root,geo,dest,edits=map(Path,sys.argv[1:5])
    apply(Earl,K,root,geo,edits,dest,1024,6,win=1)
