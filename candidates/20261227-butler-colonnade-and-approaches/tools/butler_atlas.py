"""Reproject the recessed wall independently of the fourteen shafts. Five maps in local coordinates."""
from morningside_transfer import apply
from mid_surface import *
from panelatlas import Tiles
from types import SimpleNamespace
K='Columbia/ButlerLibrary'
class Butler(Transfer):
    def customatlas(self):
        body=SimpleNamespace(m={k:(k,self.body.tri[self.names==k]) for k in dict.fromkeys(self.names)})
        def density(c):
            if c.key=='door' and np.all(abs(c.t[:,:,1]+25.10)<.0001):return 14.15
            if c.key=='door' and np.all(abs(c.t[:,:,1]+24.8)<.0001):return 6.5
            if c.key in ('door','pier','band','base'):return 1.84
            if c.key in ('wall','attic'):return 1.72
            if c.key in ('column','slope','penthouse'):return 1.15
            return .82
        t=Tiles([body],self.s,self.pad,4,density)
        return t.q,t.stat
    def project(self):
        p,n=self.pos,self.normal
        for name,step,reach in [('wall',.479,.84),('attic',.52,.78),('base',.395,.66),
                                 ('wing',.13,.385),('penthouse',.23,.52),('plant',.12,.31),
                                 ('foot',.12,.34),('slope',.081,.16),('cornice',.12,.45),
                                 ('border',.065,.14),('turf',.06,.12),('door',.395,.82),
                                 ('band',.23,.63),('pier',.42,.67),('parapet',.073,.218)]:
            use=self.part==name
            if name=='wall':
                interior=use&(n[:,1]<-.99)&(abs(p[:,0])<25.7)&(p[:,2]>5.9)&(p[:,2]<19.61)
                self.trace(interior,p[interior],n[interior],.384,.53,.16,5)
                use&=~interior
            self.trace(use,p[use],n[use],step,reach,.03,3)
        def local(q):
            a=q.copy()
            a[...,0]-=(np.clip(np.rint(a[...,0]/3.9-.5),-7,6)+.5)*3.9
            a[...,1]+=23.35;a[...,2]=0.
            return unit(a)
        sel=self.part=='column'
        self.trace(sel,p[sel],local(p[sel]),.47,1.12,.12,4)
        idx=np.where(self.names=='column')[0]
        self.smooth[idx]=local(self.body.tri[idx])
        super().project()
    def touch(self,role,v):
        if role=='Normal':
            v[np.isin(self.part,["column","turf","slope","foot"])|((self.part=='wall')&(self.normal[:,1]<-.99)&(abs(self.pos[:,0])<26.5)),:3]=[128,128,255]
        if role=='BaseColor':
            sel=np.isin(self.part,["wall","attic","pier","base","column","door","band","wing"])
            p=blend3(self.mid.tri[self.idx[sel]],self.b[sel]);f=self.mid.n[self.idx[sel]]
            x=unit(np.cross(f,np.eye(3)[np.argmin(abs(f),axis=1)]));y=np.cross(f,x)
            shade=np.zeros(len(p))
            for a in np.arange(8)*2*np.pi/8:
                ray=unit(.53*f+np.cos(a)*x+np.sin(a)*y)
                h,d,_=self.mid.cast(p+.003*f,ray)
                shade+=np.maximum(0.,1.-d/.32)
            v[sel,:3]=encode(v[sel,:3]*(1-shade/20)[:,None])
            v[self.part=='turf',:3]=[111,128,84]
if __name__=='__main__':
    root,geo,dest,edits=map(Path,sys.argv[1:5])
    apply(Butler,K,root,geo,edits,dest,1024,6,win=None)
