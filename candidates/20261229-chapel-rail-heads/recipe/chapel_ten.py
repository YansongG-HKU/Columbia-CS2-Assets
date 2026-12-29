"""Hold cutout masks and UVs fixed. Reduce numerical separation between the two elevations of each thin rail."""
from geo import *
from frames_rebate import raw
from vertex_move import relocate
K='Columbia/StPaulsChapel'
def fix(d,out,step=1.e-5):
    m=raw(d,K,2)
    p=m.p.copy()
    idx=[]
    for i in range(377,389,2):
        rows=m.tri[i:i+2]
        n=normal(rows)[0]
        axis=np.argmax(abs(n))
        assert (normal(rows)@n>.999999).all()
        ids=np.unique(m.t[i:i+2])
        assert len(ids)==4
        lo,hi=bounds(rows)
        assert np.allclose([lo[2],hi[2]],[10.45,11.20],atol=1.e-5)
        station=-21.7 if i<381 else -9. if i<385 else 9.
        assert np.max(abs(p[ids,axis]-station-n[axis]*55.e-6))<1.e-7
        p[ids,axis]=station+step*n[axis]
        idx.extend(ids.tolist())
    assert len(np.unique(idx))==24 and np.max(abs(p-m.p))<.00005
    assert np.array_equal(np.flatnonzero(np.isin(m.t,idx).any(1)),np.arange(377,389))
    r=relocate(m,p,out/'edits')
    r.update(before_m=.00011,after_m=2*step,vertex_indices=idx)
    savej(out/'records'/K/'rail.json',r)
if __name__=='__main__':fix(P(sys.argv[1]),P(sys.argv[2]))
