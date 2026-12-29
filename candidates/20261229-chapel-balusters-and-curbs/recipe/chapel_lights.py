from solid_pane import fit
from chapel_shell import K,P,sys
def lights(d,out):
    for l in (1,0):fit(d,d,K,l,out,angular=12)
if __name__=='__main__':lights(*map(P,sys.argv[1:3]))
