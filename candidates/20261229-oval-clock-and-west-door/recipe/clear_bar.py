"""Seat window bars on the visible side of the actual room plane. Keep original apertures, widths and shader UV."""
from bar_study import *
from seat_attach import revise
from wall_plane import apply
def bars(a,w):
    candidates=crossings(a,w)
    book={};skips=[];part=defaultdict(set)
    for gid,(s,ix,ids,M,dims,b,f,ang,spread,windows)in candidates.items():
        x,y,z=dims
        if not (len(s)in [10,12]and len(windows)==1 and ang>.99999 and spread<.0001 and abs(M[2])<.0001 and
              min(x,z)>.068 and min(x,z)<.092 and max(x,z)>.32 and
              (min(abs(y-.06),abs(y-.08))<.00015 or a.k=="Penn/HillCollegeHouse" and abs(y-.057)<.00015) and .004<b<.051 and f>.011):
            skips.append([gid,len(s),len(ix)]);continue
        pos=np.unique(a.t[s]);q=a.p[pos]
        # Recover the member's own exact extrusion direction, not Blender's
        # rounded plane normal. Reject bevels and non-prismatic ends.
        N=normal(a.tri[s]);best=N[np.argmax(abs(N@M))]
        if abs(best@M)<.9999999:
            skips.append([gid,len(s),len(ix)]);continue
        n=best*np.sign(best@M)
        dim=q@n;lo,hi=dim.min(),dim.max()
        if np.max(np.minimum(abs(dim-lo),abs(dim-hi)))>.00004:
            skips.append([gid,len(s),len(ix)]);continue
        face_id=int(windows[0]);W=w.tri[w.groups[face_id]]
        K=W.reshape(-1,3)@n
        if np.ptp(K)>.00012:
            skips.append([gid,len(s),len(ix)]);continue
        plane=float(K.max())
        horizontal=x>z
        book[gid]=(pos,n,dim,lo,hi,plane,face_id,horizontal,len(ix))
        part[face_id].add((round(hi-plane,3),horizontal))
    p=a.p.copy();records=[];rem=Counter()
    for gid,(pos,n,dim,lo,hi,plate,face_id,horizontal,count)in book.items():
        # Small modelling clearances only. Stagger crossing rails by 2 mm
        # if and only if the front faces were on the same station.
        coincident=horizontal and (round(hi-plate,3),False)in part[face_id]
        back=.003 if horizontal else .0015
        moved=round(plate+back-lo,5)
        side=dim<lo+.00004
        p[pos[side]]+=moved*n
        if coincident:p[pos[~side]]-=.002*n
        assert np.ptp(p[pos]@n)>.008
        assert np.min((p[pos]@n)-plate)>back-.00002
        records.append((gid,face_id,count,round((plate-lo)*1000,3),round(back*1000,2),int(coincident)*2))
    # An old bar containing a diagonal approximated by bevels is kept unchanged.
    changed=np.flatnonzero(np.any(a.p!=p,axis=1)[a.t].any(1))
    if len(changed):
        n=normal(a.tri[changed]);m=normal(p[a.t[changed]])
        bad=set(group(a)[changed[(n*m).sum(1)<.99999999]])
        if bad:
            for gid in bad:
                ix=book[gid][0];p[ix]=a.p[ix]
                skips.append([int(gid),len(a.groups[gid]),book[gid][-1]])
            records=[x for x in records if x[0]not in bad]
        revise(a,p)
    return dict(log=records,held=skips,adjusted=len(records),setback=sum(x[-1]>0 for x in records),max_penetration_mm=max((float(x[3])for x in records),default=0.))
def build(d,k,l,out):
    a=asset(d,k,l)
    cut,meta=fit(a)
    w=readmesh(d,k,l,'_Win')
    if w:meta['mullions']=bars(a,w)
    apply(a,d,out,cut,meta)
if __name__=='__main__':
 for k in sys.argv[3:]:
    for l in [1,0]:
        build(P(sys.argv[1]),k,l,P(sys.argv[2]))
