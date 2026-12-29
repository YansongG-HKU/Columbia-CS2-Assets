"""Maintain the original assemblies. Discard covered same-side patches, including entire internal caps, before considering cuts."""
from low_rect import *
from low_parts import soup,test,clusters
def only_overlap(a,large,remove_hidden,split=False):
 D,R,ns,loc=units(a);keys=list(D);G=group(a)
 valid,r,regions,dims=grid(D)
 lengths=(r[:,3:6]-r[:,:3]).astype('f8')
 areas=np.maximum(lengths,1.).prod(1)
 order=np.argsort(areas*(-1 if large else 1),kind='stable')
 panels=[];uv=[];owners=[];note=Counter();max_err=0.
 for axis in range(3):
    other=((axis+1)%3,(axis+2)%3)
    vv=valid.transpose(axis,*other)
    edges=np.diff(vv,axis=0,prepend=np.zeros_like(vv[:1])).astype(bool)
    for sign in (1,-1):
        used=np.zeros_like(edges)
        for k in order:
            x=keys[k]
            if x[6+axis]!=sign:continue
            row=regions[k];ix=D[x]
            i=row[axis];sl=tuple(slice(row[q],row[q+3])for q in other)
            live=edges[i][sl]
            tag=vv[i][sl]
            keep=(tag if sign<0 else ~tag)&live
            existing=used[i][sl]
            if existing.all():note['duplicate']+=1;continue
            if remove_hidden and not keep.any():
                if remove_hidden==1:
                    note['hidden']+=1;continue
                if remove_hidden==2 and (vv[i][sl].all()and i and vv[i-1][sl].all()):
                    note['hidden']+=1;continue
            take=~existing
            existing[:]=True
            live[keep]=False
            if take.all():t=a.tri[ix].round(4);q=a.q[ix];note['whole']+=1
            else:
                s=surface(take,*[dims[q][row[q]:row[q+3]+1]for q in other])
                t,q,error,cut=project_uv(a,ix,axis,x,s)
                max_err=max(error,max_err);note['cut']+=1;note['chart_splits']+=cut
            panels.append(t);uv.append(q);owners.extend([int(G[ix[0]])]*len(t))
    assert not edges.any(), (axis,int(edges.sum()))
 t=np.vstack(panels);Q=np.vstack(uv);o=np.array(owners)
 src=np.flatnonzero(~np.isin(np.arange(len(a.t)),loc))
 meta=dict(note,source_triangles=len(loc),result_triangles=len(t),station_error_m=np.max(abs(R*1.e-4-a.tri[loc])),max_chart_error=max_err)
 return t,Q,o,src,meta
