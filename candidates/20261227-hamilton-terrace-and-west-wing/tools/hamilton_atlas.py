"""Transfer masonry, step edges and the three central bays, all five PBR maps."""
from morningside_transfer import apply
from mid_surface import *
from panelatlas import Tiles
from types import SimpleNamespace
K='Columbia/HamiltonHall'
class Hamilton(Transfer):
    def customatlas(self):
        body=SimpleNamespace(m={k:(k,self.body.tri[self.names==k]) for k in dict.fromkeys(self.names)})
        def density(c):
            if c.key in ('door','band'):return 2.1
            if c.key in ('wall','base','attic'):return 1.58
            if c.key in ('border','eave','roof','belt'):return .66
            return 1.19
        t=Tiles([body],self.s,self.pad,4,density)
        return t.q,t.stat
    def project(self):
        p,n=self.pos,self.normal
        for name,step,reach in [('wall',.527,.88),('attic',.495,.72),('base',.395,.66),
                                 ('eave',.08,.204),('steps',.045,.09),('ramp',.06,.12),
                                 ('border',.039,.085),('roof',.12,.24),('door',.29,.57),
                                 ('band',.10,.42),('lamp',.21,.81)]:
            mask=self.part==name
            self.trace(mask,p[mask],n[mask],step,reach,.027,3)
        sel=self.part=='column'
        a=p[sel]-[0.,-4.624,0.]
        a[:,0]-=np.sign(a[:,0])*np.where(abs(a[:,0])>3.3,4.95,1.62)
        a[:,2]=0.
        self.trace(sel,p[sel],unit(a),.21,.53,.08,3)
        idx=np.nonzero(self.names=='column')[0]
        a=self.body.tri[idx]-[0.,-4.624,0.]
        a[:,:,0]-=np.sign(a[:,:,0])*np.where(abs(a[:,:,0])>3.3,4.95,1.62)
        a[:,:,2]=0.;self.smooth[idx]=unit(a)
        super().project()
    def touch(self,role,v):
        if role=='Normal':
            v[np.isin(self.part,['column','lamp','border','steps','ramp']),:3]=[128,128,255]
        if role=='BaseColor':
            sel=np.isin(self.part,['wall','base','door','band','column','attic'])
            p=blend3(self.mid.tri[self.idx[sel]],self.b[sel]);f=self.mid.n[self.idx[sel]]
            x=unit(np.cross(f,np.eye(3)[np.argmin(abs(f),axis=1)]));y=np.cross(f,x)
            shade=np.zeros(len(p))
            for a in np.arange(10)*2*np.pi/10:
                ray=unit(.53*f+np.cos(a)*x+np.sin(a)*y)
                h,d,_=self.mid.cast(p+.003*f,ray)
                shade+=np.maximum(0.,1.-d/.375)
            v[sel,:3]=encode(v[sel,:3]*(1-shade/23)[:,None])
            v[self.part=='lamp',:3]=[63,69,67]
            v[(self.part=='lamp')&(self.pos[:,2]>3.0)&(self.pos[:,2]<3.5),:3]=[107,139,148]
if __name__=='__main__':
    root,geo,dest,edits=map(Path,sys.argv[1:5])
    apply(Hamilton,K,root,geo,edits,dest,1024,6,win=None)
