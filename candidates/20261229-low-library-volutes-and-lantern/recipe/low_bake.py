"""Derive Low Library's five far maps from its validated middle tier."""
from low_edge import *
from low_ramps import ramps
from building_parts import Bake,store,OrderedDict
from sharp_shell import sharp
from surface import flat
class ColumbiaFar(Bake):
    density={'masonry':1.33,'base':.2,'roof':.78,'dome':1.08,'steps':1.36,'columns':1.78,'drum':1.26,'terrace':.77,'portico':1.55,'rails':1.22}
    reach={'masonry':(.56,1.2,.45),'roof':(.58,1.75,.32),'dome':(.76,1.8,.55),'columns':(.65,1.2,.38),
           'steps':(.5,1.34,.5),'drum':(.56,1.28,.51),'portico':(.84,1.98,.36),'rails':(.5,1.31,.52),'terrace':(.52,1.71,.53)}
def divide(x,g):
    k=np.asarray(['masonry']*len(x),'<U16')
    n=normal(x)
    k[g==274]='terrace'
    k[(g==274)&(n[:,2]<-.99)]='base'
    k[g==318]='steps'
    k[(g==0)&(n[:,2]>.2)]='roof'
    k[g==1000]='roof'
    k[g==114]='dome'
    k[(g==114)&(x[:,:,2].max(1)<=32.61)]='drum'
    k[g==477]='rails'
    k[np.isin(g,[351,341,361])]='portico'
    k[(g>361)&(g<477)]='columns'
    return OrderedDict((str(i),x[k==i])for i in dict.fromkeys(k))
def far(src,mid,out,grid=4):
    # Match the width of the octagonal wall. Keep vertical end walls and avoid changing the footprint.
    x,g=flap(mid,.10,0.,.35,True)
    x,g=ramps(x,g)
    y,q=shift_panes(src,15.5)
    t=store(out,K,divide(x,g));sharp(out,K)
    assert len(t)==500
    m=soup(t);w=soup(y)
    assert not clusters(t,(.001,))[0]['above']
    assert not test(m)['same']['count']
    e=classify(m,w)
    assert not e['return_edges']and not e['probe_edges']
    win=layer(src,2)
    layer_meta=win.write(out/'edits',np.arange(len(win.t)),y,q,flat(y),eps=1.e-8)
    savej(out/'records'/'upper_panes.json',layer_meta)
    outfbx=ColumbiaFar(mid,out/'geo',out,K,1024,5)
    outfbx.apply(grid)
