from col_key import key_caps
from clear_bar import *
from col_ledger import hidden,other
def build_col(d,k,l,out):
    a=asset(d,k,l)
    covered,box=hidden(a)
    fixtures=other(a)
    cut,meta=fit(a)
    meta['enclosed']=box
    meta['seats']=fixtures
    w=readmesh(d,k,l,'_Win')
    if k=='Columbia/DodgeHall':
        from dodge_return import slot
        w,meta['fanlight']=slot(d,l,a,w,out)
    if w:meta['mullions']=bars(a,w)
    if w and k.split('/')[-1]in ('KentHall','DodgeHall','PhilosophyHall','LewisohnHall'):meta['caps']=key_caps(a,w)
    apply(a,d,out,cut|covered,meta)
if __name__=='__main__':
 for k in sys.argv[3:]:
    for l in [1,0]:
        build_col(P(sys.argv[1]),k,l,P(sys.argv[2]))
