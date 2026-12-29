from geo import *
from palette import sample
from guard8 import ROLES
from roof_atlas import texture
from PIL import Image
from chart_stops import improve
def delta_tex(a,X,Y):
    if not hasattr(a,'resources'):
        a.resources={r:np.array(Image.open(texture(a,r)))for r in ROLES}
    n=9
    W=np.array([(i,j,n-i-j)for i in range(n+1)for j in range(n+1-i)])/n
    difs={}
    P,Q=[np.einsum('pq,nqs->nps',W,U).reshape(-1,2)for U in [X,Y]]
    for role,im in a.resources.items():
        r,s=[sample(im,pts,role)for pts in [P,Q]]
        difs[role]=float(abs(r-s).max())
    return difs
