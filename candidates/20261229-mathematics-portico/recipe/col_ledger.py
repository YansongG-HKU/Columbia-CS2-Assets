"""Confirm full enclosure in a closed opaque box. Do not use invisibility from one camera to infer containment."""
from geo import *
from wall_box import solids
from reveal_study import loose
from seat_attach import revise
def hidden(a):
    k=a.k.split('/')[-1]
    expected={'KentHall':405,'LewisohnHall':278,'PhilosophyHall':284}
    if a.level!=0 or k not in expected:return set(),{}
    group(a);free=list(a.groups.values())
    items=[]
    for s in free:
        if len(s)!=12:continue
        lo,hi=bounds(a.tri[s])
        if abs(hi-lo-.16).max()<.0001:items.append((s,lo,hi))
    assert len(items)==expected[k]
    # 9 micrometres is less than 0.05% of the clearance to the inside face.
    S=solids(a,9.e-6)
    lo=np.stack([x[1]for x in items]);hi=np.stack([x[2]for x in items])
    S=S[(S[:,3:]-S[:,:3]).min(1)>.1605]
    dist=np.minimum((lo[:,None]-S[None,:,:3]).min(2),(S[None,:,3:]-hi[:,None]).min(2)).max(1)
    assert dist.min()>.0199,(k,dist.min())
    return set(map(int,np.concatenate([r[0]for r in items]))),dict(cubes=len(items),clearance_mm=round(float(dist.min()*1000-0.009),4))
def other(a):
    p=a.p.copy();k=a.k.split('/')[-1]
    records=[];held=[]
    if k not in ('KentHall','MathematicsHall','FayerweatherHall','SchermerhornHall','LernerHall'):return []
    mask,ties=loose(a);g=group(a)
    def adjust(s,ax,old,new,name):
        idx=np.unique(a.t[s]);mov=idx[abs(a.p[idx,ax]-old)<.00006]
        assert len(mov)>1
        p[mov,ax]=new
        records.append(dict(member=int(s.min()),role=name,axis=ax,old=old,new=new))
    for ix in ties:
        lo,hi=bounds(a.tri[ix])
        x,y,z=hi-lo
        if k=='KentHall' and abs(x-4.2)<.00005 and abs(z-4.2)<.00005 and abs(y-.6)<.00005:
            # The rear plane of both jambs is 10 mm ahead of the first course
            # and up to 160 mm above the narrower upper course.
            for i in np.unique(g[ix]):
                s=a.groups[i]
                if abs(a.tri[s,:,1].min()-14.96)<.00005:adjust(s,1,14.96,14.7997,'entry')
        elif k=='FayerweatherHall' and abs(x-3.76)<.00005 and abs(z-.48)<.00005:
            adjust(ix,1,-7.8,-7.79,'plaque')
        elif k=='SchermerhornHall' and abs(z-.22)<.00005 and abs(y-.044)<.00005:
            adjust(ix,1,-11.31,-11.2637,'handle')
        elif k=='MathematicsHall' and abs(x-.1)<.00005 and abs(y-.06)<.00005 and abs(z-.6)<.00005:
            adjust(ix,2,6.78,6.75,'baluster_base');adjust(ix,2,7.38,7.42,'baluster_head')
        elif k=='LernerHall' and abs(y-.14)<.00005 and abs(z-5.16)<.00005:
            adjust(ix,1,13.43,13.42,'rear_rib')
    if len(records):revise(a,p)
    return records
