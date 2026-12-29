from avery_returns import *
from solid_pane import fit
def revise(d,out):
    build(d,out)
    for l in (2,1,0):fit(d,d,K,l,out,angular=12)
if __name__=='__main__':revise(*map(P,sys.argv[1:3]))
