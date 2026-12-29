from lerner_bar import *
from col_ledger import other
from reveal_study import loose
from vertex_move import through
from edge_class import classify
K='Columbia/LernerHall'
def build(d,out):
    for l in (1,0):
        a=asset(d,K,l)
        faces=other(a);w=readmesh(d,K,l,'_Win')
        cut,meta=fit(a)
        v=bars(a,w)
        meta.update(ribs=faces,bars=v)
        m=Mesh(a.p,a.t)
        free=loose(m)[1]
        print(l,len(faces),v['adjusted'],len(free),Counter(len(x)for x in free),classify(m,w),flush=True)
        if not out:
            for s in sorted(free,key=len,reverse=True)[:3]:print(int(s[0]),desc(m.tri[s]),flush=True)
            continue
        apply(a,d,out,cut,meta)
if __name__=='__main__':build(P(sys.argv[1]),P(sys.argv[2])if len(sys.argv)>=3 else None)
