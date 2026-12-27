"""Hamilton Hall, 8x4. Re-seat the west return and terrace, align the three portals
with the central colonnade, recover the last two window bays and turn the old
standard heads into wall lamps. All dimensions here are model-space metres."""
from cloister_detail import src,Mesh,inspect,Counter,np,save,Path,sys
from surface import Asset,normal,flat
from uv_study import footprint
from scipy.ndimage import maximum_filter
from glass_metrics import measure
K='Columbia/HamiltonHall'
def eq(x,y):return abs(x-y)<.00006
def window_dx(x,y,z):
    if y>-3.8 or y<-5.:return 0.
    if -30.75<x<-25.15:return 56.1
    if 2.3<abs(x)<4.3 and z<5.:return np.sign(x)*9.90
    return 0.
def sheets(root,out):
    a=src(root,K,1)
    def source(l,layer):return Asset(root/'staged',root/'cache',K,a.base,l,layer)
    v=source(1,'_Win');tr=v.tri.copy();stat=Counter()
    for i,g in v.groups.items():
        assert len(g)==2
        x,y,z=tr[g].mean((0,1))
        d=window_dx(x,y,z)
        if z>26.:
            tr[g]-=.12*normal(tr[g])[:,None,:]
            stat['attic_reseat']+=1
        if d:
            stat['west_to_east' if d>50 else 'portals_to_side_bays']+=1
            tr[g,:,0]+=d
    assert stat['west_to_east']==16 and stat['portals_to_side_bays']==2,stat
    # Additional lights at the first upper level. Exact 32x48 UV rectangles
    # in verified free space, shared by every tier including the far tier.
    occ=footprint(v.q,1024,1,4)
    pos=[];panes=[];atl=[]
    u=v.groups[111];assert eq(v.tri[u].mean((0,1))[0],3.3)
    for x in (-13.2,0,13.2):
        h,w=54,38
        iy,ix=np.nonzero(~maximum_filter(occ,size=(h,w),mode="constant",cval=True))
        i=0;y,b=iy[i]-h//2,ix[i]-w//2;occ[y:y+h,b:b+w]=True
        q=v.q[u];q=(q-q.min((0,1)))/np.ptp(q,axis=(0,1))
        q=(q*[32,48]+[b+3,y+3])/1024.
        pos.append([int(b+3),int(y+3)])
        panes.append(tr[u]+[x-3.3,0,0]);atl.append(q)
    P=np.concatenate([tr]+panes);Q=np.concatenate([v.q]+atl)
    info=dict(changes=dict(stat),allocated_at_1024=pos,layers={})
    for typ in ['f4','f2']:
        met=measure(Q.astype(typ).astype('f8'))
        assert not met['intersections'] and not met['small'],met
        info[typ]=met
    for l in range(3):
        ref=source(l,'_Win')
        info['layers'][l]=ref.write(out/'edits',np.arange(len(ref.t)),P,Q)
        if l<2:
            lamp=source(l,'_Gls');A=lamp.tri.copy()
            A[:,:,0]+=np.sign(A[:,:,0])*1.79
            A[:,:,1]+=2.08
            info['layers'][l]['glass']=lamp.write(out/'edits',np.arange(len(A)),A,lamp.q,lamp.n)
    return info
def build(root,out,l):
    a=src(root,K,l);t=a.tri.copy();cut=np.zeros(len(t),bool)
    st=Counter();N=a.n.copy();Q=a.q.copy();extra=[];texture=[];locked=np.zeros(len(t),bool)
    def add(v,q):extra.append(v);texture.append(q)
    def block(i,x,X,y,Y,z,Z):
        g=a.groups[i];q=a.q[g];v=a.tri[g]
        assert len(g)==12
        v=(v-v.min((0,1)))/np.ptp(v,axis=(0,1))
        return v*[X-x,Y-y,Z-z]+[x,y,z],q
    def box(*args):add(*block(*args))
    # The original block overlap is hidden behind duplicate quoins in the near mesh.
    # Stop each course exactly at its main wall, including the thin attic and roof planes.
    core=12 if l else 54
    wing=49 if l else 1531
    middle=a.groups[core];u=t[middle]
    u[:,:,1][eq(u[:,:,1],-3.8)]=-4.30
    # Match the stored west wall vertex at native FBX precision.
    u[:,:,1][eq(u[:,:,1],-4.30)]=-4.30
    # First cornice run spans the main wing and used to pass through the return.
    for gidx in (98 if l else 3062,):
        ids=np.sort(middle);ids=ids[(ids>=gidx)&(ids<gidx+6)]
        assert len(ids)==6
        g0=np.where(np.isin(middle,ids))[0]
        full=np.where(np.isin(middle,np.sort(middle)[65:71]))[0]
        assert len(full)==6 and eq(u[full,:,1].min(),-4.575)
        # Keep the shallow drip course back from the eastern return's nose.
        for idx in np.r_[g0,full]:
            u[idx,:,0][eq(u[idx,:,0],-31.3)]=-24.525
    t[middle]=u
    # Wing bands, main and side cornices as scarf joints. At the external corners
    # two ends meet at a common plane, without coplanar top surfaces.
    for i,g in sorted(a.groups.items()):
        v=t[g];lo=v.min((0,1));hi=v.max((0,1));dx,dy,dz=hi-lo
        x,y,z=lo;X,Y,Z=hi;cx,cy,cz=(lo+hi)/2
        U,V,W=v[:,:,0],v[:,:,1],v[:,:,2]
        if i==core:continue
        if len(g)==2 and eq(z,25.6):
            cut[g]=True;st['underside']+=1;continue
        if i==(36 if l else 78) or i==(85 if l else 1609):
            W[eq(W,z)]=24.80
        if i==6:
            # Side and rear footings keep their reach. The entrance toe must
            # stay behind the face of the wooden doors at the new datum.
            V[eq(V,y)]=-4.51
        if dx>60 and (eq(y,-4.42) or eq(y,-4.44) or eq(y,-4.34) or eq(y,-4.18) or eq(y,-4.35)):
            V[eq(V,y)]=round(y,2)
        if x<-30.9 and abs(x-round(x,2))<.000006 and dx>6.0 and y<0 and Y<12.3:
            U[eq(U,x)]=round(x,2)
        if wing<=i<=(97 if l else 1621):
            assert Y>-4.
            V[eq(V,Y)]=-4.51 if i==wing+6 else round(-4.3+(dx-6.5)*(-.5),2)
            st['wing_courses']+=1
        if 24.9<z<25.55 and len(g)==12:
            if dx>60 and y<0:
                U[eq(U,x)]=-24.8
            if (eq(z,25.1) or eq(z,25.3)) and dx<1.11 and dy>7:
                # Vertical runs between the outside corners.
                if cx>0:
                    V[eq(V,y)]=-4.165 if cx>0 else -4.30;V[eq(V,Y)]=11.865
                elif cy>0:
                    V[eq(V,y)]=-4.165 if cx>0 else -4.30;V[eq(V,Y)]=11.865
                elif cx<-31.:
                    V[eq(V,y)]=-11.965;V[eq(V,Y)]=-4.3
                else:
                    V[eq(V,y)]=-11.965;V[eq(V,Y)]=-5.4 if eq(z,25.3) else -4.905
                st['eave_returns']+=1
            if (eq(z,25.1) or eq(z,25.3)) and max(dx,dy)>6.:
                if dx>1.11:
                    # Complete the mitres of the overhanging fascia.
                    outer=.605 if eq(z,25.1) else 1.10
                    U[eq(U,X)]= (31.3 if X>0 else -24.8)+outer
                    U[eq(U,U.min())]=-31.3-outer if y<-8 or y>0 else -24.935
                    if y<-8:V[eq(V,Y)]=-11.965
                    elif y<0:V[eq(V,Y)]=-4.165
                    else:V[eq(V,y)]=11.865
                else:
                    if cx>0:U[eq(U,x)]=31.165
                    elif cx<-30:U[eq(U,X)]=-31.165
                    else:U[eq(U,x)]=-24.935
            if eq(z,25.3) and eq(dz,.12):
                cut[g]=True;st['buried_brackets']+=1
            if eq(z,25.12) and eq(dz,.16):
                # Tiny dentils in the source are hidden in the band. For visible
                # edges expose only the lower 75 mm, seating the rest inside it.
                if (cx<-24.70 and -5.1<cy<-4.30) or (dx<.2 and abs(cx)>24. and any(eq(cy,val) for val in (12.,-4.3,-12.1))):
                    cut[g]=True;st['buried_dentils']+=1
                else:
                    W-=.095;st['dentils']+=1
        if not l and len(g)==24 and eq(dz,.5) and 5.89<z<24.:
            if i in range(451,811) or i in range(2702,3062):
                # Straight run along the west side, not two overlapping corners.
                cut[g]=True;st['internal_quoins']+=1
            if eq(Z,12.4):W[eq(W,Z)]=12.145
            # Do not let quoin noses cross the extreme side-window opening.
            if x<-30 and eq(X,-30.3):U[eq(U,X)]=-30.415
            if X>30 and eq(x,30.3):U[eq(U,x)]=30.415
            if eq(z,23.9) and eq(Z,24.4):cut[g]=True
        if i in range(223 if l else 6601,15985 if l else 30655):
            # Move the complete attic assembly back with its pane.
            if z>25.85:
                if cy<-11.4:v[:,:,1]+=.12
                elif cy>11.57:v[:,:,1]-=.12
                elif -5.<cy<-3.9:v[:,:,1]+=.12
                elif cx>30.8 or -25.00<cx<-24.2:v[:,:,0]-=.12
                elif cx<-30.8:v[:,:,0]+=.12
                else:raise ValueError((i,lo,hi))
                st['attic']+=1
            # Seat jambs, sills and heads. Keep all front edges and sight lines.
            if z>=.99 and (dx>.80 or dy>.80 or (eq(dz,.5) and max(dx,dy)>.32)):
                ax=1 if dx>dy else 0
                s=1 if (cy>0 if ax else cx>0 or -25.1<cx<-24.) else -1
                r=v[:,:,ax]*s
                pos=r.min()
                if ax==0:
                    wall=31.30 if s<0 or cx>0 else -24.80
                elif cy>0:wall=12.
                else:wall=12.10 if cy<-8. else 4.30
                wall+=.12 if z<5. else (-.12 if z>25. else 0.)
                if .001<pos-wall<.225:
                    v[:,:,ax][eq(r,pos)]=(wall-.007)*s;st['reveals']+=1
            if not l and eq(dz,.08) and max(dx,dy)>1.:
                # Set the transoms proud of the jamb and mullion crossings.
                ax=1 if dx>dy else 0
                sign=1 if (cy>0 if ax else cx>0 or -25.1<cx<-24.) else -1
                v[:,:,ax]+=sign*.006;st['transoms']+=1
            if 2.25<cx<4.35 and -4.75<cy<-4.29 and 5.89<z<8.9 and Z<9.36:
                for nx in (-13.2,0.,13.2):add(v+[nx-3.3,0.,0.],a.q[g])
                st['clerestory_parts']+=3
            U+=window_dx(cx,cy,cz)
        if (15985 if l else 30655)<=i<(16201 if l else 30979):
            if eq(z,0.):cut[g]=True;continue
            # Three door pairs below three plain seal tablets. Trim the back
            # of the surround into the wall, keeping the original panel bevel.
            center=13.2*round(cx/13.2)
            loc=3.3*round(cx/13.2)
            if z>6.:
                U[:]=(U-center)*.77+loc;V-=.519;V[eq(V,Y-.519)]=-4.748
                W[:]=4.448+(W-6.95)*.417
            elif z>5.2:
                U[:]=(U-center)*3.105/dx+loc
                V[eq(V,Y)]=-4.405
            else:
                U[:]=(U-center)*(2.83/(3. if center else 3.6))+loc
                W[:]=.68+(W-.96)*(4.58/4.3)
                V[eq(V,-4.45)]=-4.405
                V[V< -4.514]-=.078
            st['portals']+=1
        if (16201 if l else 30979)<=i<(33058 if l else 62614) and -8<cy<-6. and abs(cx)<4:
            # Reuse the two complete glass lamps and upper bronze housings.
            foot=v[:,:,2].max(1)<.001
            cut[g[(v[:,:,2].max(1)<=2.60001)&~foot]]=True
            if foot.any():
                assert foot.sum()==10
                tip=v[foot]
                cx=round(float(cx),1)
                near=v[eq(v[:,:,2],2.60)]
                target=(tip[:,:,:2]-[cx,-7.0])*(.08/.35)+[cx,-7.0]
                dist=np.linalg.norm(near[None,None,:,:2]-target[:,:,None,:],axis=3)
                assert dist.min(2).max()<.00005
                v[foot]=near[dist.argmin(2)]
                st['wall_lamp_base']+=1
            U+=np.sign(cx)*1.79;V+=2.08;st['lamp']+=1
        if (33058 if l else 62614)<=i<(33666 if l else 63798):
            if len(g)>100:
                # Three-stage shafts. Fix inner-facing frusta by checking the
                # radial component, holding each loop UV with its old vertex.
                r=normal(v);p=v.mean(1);c=np.c_[p[:,0]-cx,p[:,1]-cy]
                bad=np.sum(r[:,:2]*c,1)<-.00001
                v[bad]=v[bad,::-1]
                Q[g[bad]]=Q[g[bad],::-1]
                st['column_winding']+=int(bad.sum())
                V-=.144
                W[:]=np.interp(W,[6.08,6.39,6.48,11.10,11.60,11.66],[6.08,6.39,6.48,14.78,15.28,15.34])
                r=normal(v);sides=abs(r[:,2])<.01
                n=flat(v)
                u=v[sides]-[cx,cy-.144,0.]
                u[:,:,2]=0.;u/=np.linalg.norm(u,axis=2,keepdims=True)
                n[sides]=u;N[g]=n;locked[g]=True
            elif z>10.:
                W+=3.68
        if len(g)==116 and eq(Z,.08) and abs(cx)<10:
            # No grass meshes. Open turf borders are shortened at the walk.
            V[:]=-15.+(V+15.)*(7.23/7.80)
        t[g]=v
    # Use the previous staircase stone as the donor, including the cut end.
    ref=(16093 if l else 30835)
    for r in range(4):
        y=-7.59+r*.355
        box(ref+6*r,-5.54,5.54,y,(-7.59+(r+1)*.355 if r<3 else -4.405),0.,(r+1)*.17)
    v,q=block(ref,5.54,13.354,-6.49,-4.84,0.,.68)
    v[:,:,2][v[:,:,0]>6.]*=.004/.68;add(v,q)
    for x in (-5.19,5.19):
        v,q=block(16015 if l else 30829,x-.096,x+.096,-4.986,-4.405,2.545,2.678)
        add(v,q)
    change=(np.max(abs(t-a.tri),axis=(1,2))>1.e-7)&~cut
    rotate=change&~locked&(np.linalg.norm(normal(a.tri)-normal(t),axis=1)>.000006)
    N[rotate]=flat(t[rotate])
    P=np.concatenate([t[change]]+extra);uv=np.concatenate([Q[change]]+texture)
    n=np.r_[N[change],flat(np.concatenate(extra))]
    print(l,dict(st),flush=True)
    md=a.write(out/'edits',np.flatnonzero(cut|change),P,uv,n,eps=1.e-7)
    return dict(operations=dict(st),mesh=md)
if __name__=='__main__':
    base,out=map(Path,sys.argv[1:3])
    records=sheets(base,out)
    records['levels']=[build(base,out,l)for l in [0,1]]
    save(out/'hamilton.json',records)
