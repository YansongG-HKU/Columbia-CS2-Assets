"""Place both door leaves in front of the bottom course without moving the stair,
stone frame or plinth. Input is the first repaired 3x5 revision after UV repair."""
from anchor_faces import fbx,shift
from earl_detail import K,eq,Path,save,sys
from morningside_shell import groups
import numpy as np
def move(root,out,l):
    f,m=fbx(root,K,l);d=out/'edits'/K/f.name
    p=m.p.copy();ct=0;panels=0;abaci=0
    for i,g in groups(m).items():
        ix=np.unique(m.t[g])
        a=p[ix];lo=a.min(0);hi=a.max(0)
        if len(g)==48 and eq(lo[0],-1.7) and eq(lo[1],-15.1) and eq(lo[2],1.6):
            sel=eq(a[:,1],-14.88);assert sel.sum()==4
            p[ix[sel],1]-=.048;ct+=1
        elif len(g)==12 and eq(lo[2],11.68) and eq(hi[2],11.8) and lo[1]<-16.6:
            # Retain the sculpted scrolls on either side of the capital.
            # Extend the abacus down to the central seat, 60 mm lower.
            p[ix[eq(a[:,2],11.68)],2]=11.62;abaci+=1
        elif len(g)==12 and eq(lo[1],-14.925) and eq(hi[0]-lo[0],.85):
            p[ix,1]-=.048;panels+=1
    assert abaci==4 and ct==1 and panels==(0 if l else 6)
    d.parent.mkdir(exist_ok=True,parents=True)
    return dict(abaci=abaci,recess=ct,panels=panels,mesh=shift(f,m,d,p))
if __name__=='__main__':
    root,out=map(Path,sys.argv[1:3])
    save(out/'door.json',[move(root,out,l)for l in (0,1)])
