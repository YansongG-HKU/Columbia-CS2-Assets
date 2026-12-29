from low_tiles import *
from low_joint import split
def send(d,src,uv,out,far=True):
    info={};walls,sky,tile,parts,summary=windows(d)
    for a,(x,rough,n,g,col,notes),q in zip([asset(d,K,l)for l in [0,1]],src,uv):
        x,q,n,g,notes['stations']=split(x,q,n,g,a.level)
        direction=normal(x)
        assert not affected(q).any()and (n*direction[:,None]).sum(2).min()>.1
        # Hard corners remain separate control points while authored curved loop normals survive.
        _,labels=np.unique(np.c_[g,direction.round(4)],axis=0,return_inverse=True)
        m=a.write(out/'edits',np.arange(len(a.t)),x,q,n,sections=labels.ravel(),eps=1.e-8)
        print(a.level,m['after'],m['delta_bytes'],flush=True)
        assert m['after']==len(x)
        info[str(a.level)]=dict(body=m,operations=notes)
    for l in range(3 if far else 2):
        w=layer(d,l)
        y=sky if l==2 else walls
        write=w.write(out/'edits',np.arange(len(w.t)),y,tile,flat(y),eps=1.e-8)
        info.setdefault(str(l),{})['panes']=write
    savej(out/'records'/'body.json',info);savej(out/'records'/'windows.json',summary)
