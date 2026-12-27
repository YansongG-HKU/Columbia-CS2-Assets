"""Butler Library. Restore the east/west approach surfaces, support the
attic parapet, separate the doorway and realign the lights. Local metres."""
from cloister_detail import src,Mesh,inspect,Counter,np,save,Path,sys
from surface import normal,flat,Asset
from glass_metrics import measure
from uv_study import footprint
from scipy.ndimage import maximum_filter
from stpaul_shell import prism
K='Columbia/ButlerLibrary'
def eq(x,y):return abs(x-y)<.00006
def terrace():
    # Per the earlier access study: 11 m slopes and 0.494 m difference in height.
    path=[(0.,-30.75),(0.,30.75),(.006,30.75),(.50,19.75),(.50,-19.75),(.006,-30.75)]
    return prism(path,1,-27.38,-24.5)
def windows(root,out):
    base=src(root,K,0).base
    def asset(l,tag):return Asset(root/'staged',root/'cache',K,base,l,tag)
    w=asset(1,'_Win');t=w.tri.copy();q=w.q.copy()
    info={}
    source=w.groups[69];rear=w.groups[391]
    assert eq(t[rear].mean((0,1))[1],27.06)
    assert eq(t[source].mean((0,1))[0],25.35)
    t[rear]=t[source]+[-50.70,0.,0.]
    # Reuse the vacated window chart but bind its left and right sides in the new front view.
    uv=w.q[source];uv=(uv-uv.min((0,1)))/np.ptp(uv,axis=(0,1))
    q[rear]=uv*np.ptp(w.q[rear],axis=(0,1))+w.q[rear].min((0,1))
    occupied=footprint(q,1024,1,4)
    y,x=np.argwhere(~maximum_filter(occupied,size=(50,38),mode='constant',cval=True))[0]
    new=(uv*[28,40]+[x-14,y-20])/1024.
    T=np.r_[t,t[source]+[-31.20,0.,0.]]
    Q=np.r_[q,new]
    for dtype in ['f4','f2']:
        info[dtype]=a=measure(Q.astype(dtype).astype('f8'))
        assert not a['small'] and not a['intersections'],a
    for l in range(3):
        a=asset(l,'_Win')
        r=a.write(out/'edits',np.arange(len(a.t)),T,Q)
        if l<2:
            b=asset(l,'_Gls');P=b.tri.copy()
            P[:,:,0]-=np.sign(P[:,:,0])*3.29
            # A closed metal insert hid all side glazing inside it. Put the
            # glass just outside that insert and seat its cap in the upper hood.
            D=P[:,:,:2]-np.stack((np.sign(P[:,:,0])*2.56,np.zeros_like(P[:,:,0])-25.10),axis=2)
            hi=P[:,:,2]>3.4
            P[:,:,:2]+=D*(np.where(hi,.231,.214)/.15-1)[:,:,None]
            P[:,:,2]=np.where(hi,3.568,3.103)
            r['glass']=b.write(out/'edits',np.arange(len(P)),P,b.q,flat(P))
        info[l]=r
    return info
def body(root,out,l):
    a=src(root,K,l);t=a.tri.copy();Q=a.q.copy();N=a.n.copy()
    st=Counter();cut=np.zeros(len(t),bool);extra=[];extra_uv=[]
    def add(b,q):extra.append(b);extra_uv.append(q)
    # The seven source core boxes share some welded corners. Address faces by
    # complete sub-box, using the same indices for both halves of the FBX split.
    def subsection(first,n,group):
        g=np.sort(a.groups[group]);size=len(g)//2;idx=np.flatnonzero((g[:size]>=first)&(g[:size]<first+n))
        assert len(idx)==n
        return g[np.r_[idx,idx+size]]
    def plain(target,donor=308):
        g=a.groups[donor];r=normal(target)@normal(a.tri[g]).T
        indices=g[r.argmax(1)]
        add(target,a.q[indices])
    def mapping(i,b):
        g=a.groups[i];v=a.tri[g]
        assert len(v)==12
        u=(v-v.min((0,1)))/np.ptp(v,axis=(0,1))
        lo,hi=np.asarray(b[:3]),np.asarray(b[3:])
        add(lo+u*(hi-lo),a.q[g])
    # Existing base has only sides and a top. Close its exact underside, also
    # bearing the front block that used to begin 45 cm above the ground.
    cap=a.groups[20]
    g=cap[normal(t[cap])[:,2]>.9999]
    assert len(g)==2
    p=t[g,::-1].copy();p[:,:,2]=0.;add(p,Q[g,::-1])
    mapping(308,[-29.75,-24.50,0.,29.75,-22.5,.45])
    landing=terrace()
    plain(landing)
    # Use continuous, solid right and left approach slabs. Replace the former
    # three steps, four light standards in the walk and overlapping window over the rear door.
    cut[a.groups[16433 if l else 44313]]=True
    g=subsection(15,5,5)
    p=t[g];p[:,:,1][eq(p[:,:,1],26.99)]=-14.20;t[g]=p
    for i in (5,10):
        g=subsection(i,5,5);p=t[g];p[:,:,1][eq(p[:,:,1],-14.19)]=-14.2;t[g]=p
    # Recess the short parapet into the existing front wall. Seat the main rear returns.
    for i,j,k in ((233,6,0),(245,6,0),(239,6,227),(251,6,227)):
        g=subsection(i,j,k);p=t[g]
        y=p[:,:,1];y[eq(y,y.max())]=26.65 if k==0 else 26.60
        t[g]=p
    # Reseat the pair of end-wall panels and restore the missing fourth side of the letter band.
    for i,g in sorted(a.groups.items()):
        p=t[g];low=p.min((0,1));hi=p.max((0,1));cx,cy,cz=(low+hi)/2
        x,y,z=low;X,Y,Z=hi;dx,dy,dz=hi-low
        U,V,W=p[:,:,0],p[:,:,1],p[:,:,2]
        if i in [0,5,20,227,16433 if l else 44313]:continue
        if eq(z,0.) and y<-26. and 11.<abs(cx)<23. or 3.69<z<3.71 and y<-26. and 11.<abs(cx)<23.:
            cut[g]=True;st['posts']+=1;continue
        if len(g)==24 and eq(Z,28.48) and abs(cx)>39.35 and Y>27.:
            W[eq(W,Z)]=28.391
        if i==308:
            U[eq(abs(U),29.90)]=np.sign(U[eq(abs(U),29.90)])*29.75
        if i in (30,35,46,52,64,70):
            V[eq(V,Y)]=-14.20
        if len(g)==10 and eq(z,0.) and eq(Z,.25) and abs(cx)>35.:
            face=normal(p)[:,2]>.99;assert face.sum()==2
            bottom=p[face,::-1].copy();bottom[:,:,2]=0.
            add(bottom,Q[g[face],::-1]);st['planter_bottom']+=1
        if len(g)==8 and eq(z,0.) and eq(Z,.30) and abs(cx)>35.0:
            # Turf remains at +0.300 on its own mesh. Fill to 10 mm below it
            # to prevent the opposing sides showing through from underneath.
            W[eq(W,z)]=.249
            donor=a.groups[308]
            cap=donor[normal(t[donor])[:,2]>.99]
            q=Q[cap]
            pp=t[cap].copy()
            for d,l0,h0 in [(0,x,X),(1,y,Y)]:
                h=pp[:,:,d];h[:]=l0+(h-h.min())/np.ptp(h)*(h0-l0)
            pp[:,:,2]=.29
            add(pp,q);st['planter']+=1
        if i in (257,262):
            V[eq(V,Y)]=-22.173 if i==257 else -22.128
            st['front_parapet']+=1
        if i in (97,113):V[eq(V,Y)]=27.
        if i in (129,145):V[eq(V,y)]=-22.20
        if i in (134,150):V[eq(V,y)]=-22.20
        if i in (81,86):
            U[:]=np.sign(U)*(40.9 if i==86 else 40.495)
        if i in (160,165,187,192):
            end=.8 if i in (165,192) else .44
            side=abs(U)>40.
            U[side]=np.sign(U[side])*(40.+end)
        if i==(4310 if l else 11794):
            # A 25 cm lip was attached to the frieze by a single edge.
            # Continue the upper three courses to the solid central wall.
            ids=np.sort(g);upper=np.isin(g,np.r_[ids[6:11],ids[17:]])
            V[upper[:,None]&eq(V,-24.60)]=-22.20
            st['high_band']+=1
        if i in ([4321,4326] if l else [11805,11810]):
            V[eq(V,Y)]=-22.20
            st['high_band']+=1
        if len(g)==24 and abs(cx)>39. and y< -21.5:
            V[eq(V,-22.2)]=-22.2;U[eq(abs(U),40.)]=np.sign(cx)*40.
        if i in (102,118):V[eq(V,Y)]=27.
        if i in (124,140):
            # Trim the horizontal corner returns where the wing bands meet.
            for start in ([183] if i==124 else [156]):
                front=np.sort(g);idx=np.where((front[:9]>=start)&(front[:9]<start+4))[0]
                jj=front[np.r_[idx,idx+9]]
                front_mask=np.isin(g,jj)
                U[front_mask]=np.clip(U[front_mask],-40.,40.)
        if eq(z,5.60) and eq(Y,27.25) and dx>59.:
            V[eq(V,y)]=27.08
        # Restore one centered pair of doors, leave the two existing wall lamps independent.
        if y< -24.491 and X<4.4 and x>-4.4 and Z<5.56 and z>.4:
            if eq(z,.50) and eq(Z,4.80) and cx>0 and len(g)==46:
                U-=1.95;st['door_pair']+=1
            elif eq(y,-24.625) and cx>0:
                U-=1.95;st['door_panels']+=1
            elif eq(y,-25.10) and eq(z,4.80) and cx>0:
                U-=1.95;W[eq(W,Z)]=5.455;st['door_lintel']+=1
            else:
                cut[g]=True;st['old_bays']+=1;continue
        if y<-25.04 and 5.52<abs(cx)<6.18 and z>2.9 and Z<4.:
            U-=np.sign(cx)*3.29;st['lanterns']+=1
        if len(g)==2 and eq(cy,-24.56) and eq(cx,-5.85):
            cut[g]=True;st['blocked_front']+=1;continue
        if abs(cx)<1.5 and y>27.004 and z>=1.849 and Z<5.72:
            if eq(y,27.075) and abs(cx)>.11:pass
            else:cut[g]=True;st['rear_frames']+=1;continue
        if 26.99<y and abs(cx)<1.55 and Z<4.61 and (eq(dy,.30) or eq(y,27.075)):
            V[V>27.012]+=.085
            W[eq(W,.50)]=.45;st['rear_door']+=1
        if eq(y,27.) and eq(z,4.6) and abs(cx)<.06 and len(g)==12:
            V[eq(V,Y)]=27.625
        if eq(z,10.75) and len(g)==44 and abs(cx)<25.:
            cut[g]=True;st['arches']+=1;continue
        if eq(z,25.85) and eq(Z,26.35) and eq(y,-22.77):
            W[eq(W,Z)]=26.031;st['upper_keys']+=1
        if eq(z,19.90) and eq(dz,1.20) and eq(y,-22.32) and abs(cx)>30:
            W[eq(W,z)]=19.16;W[eq(W,Z)]=20.14;st['cross_band']+=1
        if not l and eq(y,-24.63) and eq(dy,0.) and z>20.88 and Z<21.5:
            # Original front-only letters are separated by 3 cm of air.
            # Return the contour to the frieze without a coplanar backing.
            V[:]=-24.621;st['letters']+=1
            edges={}
            for face,(tri,uv) in enumerate(zip(p,Q[g])):
                for ia in range(3):
                    ib=(ia+1)%3;ic=(ia+2)%3
                    u0=tuple(tri[ia].round(6));u1=tuple(tri[ib].round(6))
                    if (u1,u0) in edges:del edges[u1,u0]
                    else:edges[u0,u1]=(tri[[ia,ib]],uv[[ia,ib,ic]])
            for (a0,b0),(f,triuv) in edges.items():
                pa,pb=f;ua,ub,uc=triuv
                d=np.array([0.,.025,0.])
                add(np.array([[pb,pa,pa+d],[pb,pa+d,pb+d]]),np.array([[ub,ua,.8*ua+.2*uc],[ub,.8*ua+.2*uc,.8*ub+.2*uc]]))
        if 5.65<z<19.8 and 25.62<abs(cx)<29.48 and -25.<cy<-24.51 and Y< -24.58:
            if (dx>.5 or eq(dz,.50))and z>=14.2:
                V[eq(V,Y)]=-24.493;st['end_windows']+=1
        if 1.73<z<5.55 and -24.92<y< -24.50 and Y<-24.505 and 4.48<abs(cx)<27.:
            if dx>1.72 or eq(dz,.5):
                V[eq(V,Y)]=-24.494;st['lower_windows']+=1
        # Lintels over the last row at the side wings share a plane with the stone belt.
        if 25.49<z<25.51 and Z<26. and abs(cx)>30.:
            if eq(x,-40.2)or eq(X,40.2):U[eq(abs(U),40.20)]=np.sign(cx)*40.216
            if eq(y,-22.4):V[eq(V,y)]=-22.416
        if abs(z-25.95)<.0001 and abs(dz-.5)<.0001 and (Y>27.01 or abs(cx)>39.9):
            # Shorten the end of the keystone below the next pane.
            W[eq(W,Z)]=26.16;st['key']+=1
        if not l and eq(dz,.08) and max(dx,dy)>1.36 and z>1. and z<28.:
            if dy>dx and abs(cx)>39.9:U+=np.sign(cx)*.006
            elif dy<dx and (cy>26.9 or cy<-22.22):V+=np.sign(cy)*.006
            st['transoms']+=1
        if 24.76<cx<25.92 and y<-24.505 and Y<-24.46 and z>1.70 and Z<5.56:
            add(p+[-50.7,0.,0.],Q[g]);st['west_frame']+=1
        t[g]=p
    assert st['door_pair']==st['door_lintel']==st['blocked_front']==1 and st['lanterns']==4 and st['arches']==13,st
    # Exact common stations at wall returns. Source FBX float coordinates
    # differ by several microns between otherwise adjoining boxes.
    for i,g in a.groups.items():
        if i>308:continue
        p=t[g];q=p.round(4)
        ok=abs(p-q)<1.8e-5
        p[ok]=q[ok]
        t[g]=p
    changed=(abs(t-a.tri).max((1,2))>1.e-7)&~cut
    turn=changed&(np.linalg.norm(normal(a.tri)-normal(t),axis=1)>.000006)
    N[turn]=flat(t[turn])
    P=np.concatenate([t[changed]]+extra);uv=np.concatenate([Q[changed]]+extra_uv)
    n=np.r_[N[changed],flat(np.concatenate(extra))]
    print(l,st,flush=True)
    r=a.write(out/'edits',np.flatnonzero(cut|changed),P,uv,n,eps=1.e-7)
    return dict(operations=dict(st),mesh=r)
if __name__=='__main__':
    base,out=map(Path,sys.argv[1:3])
    rows=windows(base,out)
    save(out/'butler.json',dict(windows=rows,levels=[body(base,out,l)for l in (0,1)]))
