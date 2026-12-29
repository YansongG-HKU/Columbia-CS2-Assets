"""Place the four existing corner caps against their eye-visible cornice extents."""
from low_fcoat import *
from rock_visibility import check
from geo import project,raster
def flap(d,corner=.10,limit=.10,wings=.35,adjust=True):
    t,g=coat(d,limit,corner,0.,adjust)
    # Upper return follows the original four horizontal cap tops. Undersides are open.
    ids=(g==0)&(t[:,:,2].min(1)>19.5999)&(t[:,:,2].max(1)<19.6001)
    assert ids.sum()==8
    w=t[ids];coord=w[:,:,0];cy=w[:,:,1]
    coord[np.abs(coord-21.5)<.0001]+=wings;coord[np.abs(coord+21.5)<.0001]-=wings
    cy[np.abs(cy+12.5)<.0001]-=wings;cy[np.abs(cy-30.5)<.0001]+=wings
    t[ids]=w
    return t,g
