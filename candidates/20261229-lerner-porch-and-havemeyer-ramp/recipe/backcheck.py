from visibility import cover
from visibility_street import exposure
from geo import *
def measure_surfaces(a):
    ix=np.arange(len(a.t))
    f,r=exposure(a,ix,n=9,num=32)
    return dict(triangles=len(ix),front=list(map(int,f)),back=list(map(int,r)),sum_back=int(sum(r)))
if __name__=='__main__':
 k=sys.argv[1]
 for dn in sys.argv[2:]:
    a=readmesh(P(dn),k,2)
    r=measure_surfaces(a)
    savej(P('log')/('sides-'+dn+'.json'),r)
    print(dn,k,r['sum_back'],flush=True)
