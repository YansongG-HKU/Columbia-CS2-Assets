"""Repair the source 3x5 object, preserving the 8-rise version's original footprint.
See the separate long-stair study for the 22-rise 3x6 option."""
from cloister_detail import src,finish,Mesh,inspect,Counter,np,save,Path,sys
from surface import normal
K="Columbia/EarlHall"
def eq(x,y):return abs(x-y)<.00006
def repair(root,out,l):
    a=src(root,K,l);t=a.tri.copy();cut=np.zeros(len(t),bool);st=Counter()
    # End prisms lie inside the larger roof skins and have the same roof plane.
    # Verify the complete inclusion, including both halves of the ridge.
    for i in ([279,284,289] if l else [2103,2108,2113]):
        g=a.groups[i]
        u=t[g].reshape(-1,3)
        axis=int(np.ptp(u[:,0])<np.ptp(u[:,1]))
        main=np.array([7.45,7.85])[axis]
        height=15.54+.35*(main-abs(u[:,axis]-3.45*axis))
        assert (u[:,2]<height+.00004).all() and u[:,2].min()>15.54
        assert len(g)==8
        cut[g]=True;st['embedded_gables']+=1
    for i,g in sorted(a.groups.items()):
        v=t[g];lo=v.min((0,1));hi=v.max((0,1));dx,dy,dz=hi-lo
        x,y,z=lo;u=v[:,:,0];w=v[:,:,1];h=v[:,:,2]
        if i==(1420 if l else 3424):
            # Lower only the inside of the collar. The finial's top stays at +33.4.
            assert eq(dx,.60) and eq(hi[2],33.4)
            h[eq(h,z)]=31.701;st['finial']+=1
        if len(g)==12 and eq(z,15.5) and eq(dz,.25):
            # Cut the returns where they enter the longer cornices.
            if eq(dx,.9) and (eq(dy,11.4) or eq(dy,6.4)):
                w[eq(w,-3.6)]=-4.7
                w[eq(w,10.5)]=11.6
                w[eq(w,16.90)]=16.7
                st['cornice']+=1
            if eq(dx,2.5) and eq(dy,.9):
                u[eq(abs(u),9.15)]=np.sign(x)*8.95
                st['cornice']+=1
        if i==48:
            # 16 of the dense window rays hit this horizontal band exactly.
            # Retain a 4 cm projection, recessed 20 mm from arched glazing.
            u[:]=np.sign(u)*8.99;st['arch_course']+=1
        if len(g)==24 and eq(dz,.5):
            if eq(hi[2],5.5):
                h[eq(h,5.50)]=5.49;st['quoin_course']+=1
            if max(abs(x),abs(hi[0]))>9 and 5.6-.0001<=z<=9.101:
                # Stop at the frame jamb instead of projecting through its glass.
                mask=abs(u)<8.54
                if mask.any():u[mask]=np.sign(u[mask])*8.54;st['wing_quoin']+=1
        if (x<-7 or x>7) and 5.79<z<9.12 and eq(dz,3.12) and eq(dx,1.24):
            back=-3.83 if y<0 else 10.73
            assert eq(w.max() if y<0 else w.min(),back)
            w[eq(w,back)]=(-3.791 if y<0 else 10.691)
            st['side_reveals']+=1
        t[g]=v
    assert st['side_reveals']==4 and st['finial']==1 and st['cornice']==8,st
    if not l:
        # Offset horizontal bars by a few mm at the crossings. Use the original
        # outward direction (including the six radial windows on the drum).
        m=Mesh(a.p,a.t)
        _,(_,I,J,A,H)=inspect(m)
        parent=np.empty(len(t),int)
        for i,g in a.groups.items():parent[g]=i
        adjust={}
        for s in np.where(H>0)[0]:
            i,j=parent[I[s]],parent[J[s]]
            if max(len(a.groups[i]),len(a.groups[j]))!=12:continue
            n=m.n[I[s]];v=t[a.groups[i]];q=t[a.groups[j]]
            if abs(n[2])>.001:continue
            if np.ptp(v[:,:,2])>np.ptp(q[:,:,2]):i,j=j,i;v,q=q,v
            if np.ptp(v[:,:,2])>.081 or np.ptp(q[:,:,2])<1.99:continue
            if i in adjust:assert n@adjust[i]>.998
            adjust[i]=n
        for i,n in adjust.items():t[a.groups[i]]-=.006*n
        st['sash_crossings']=len(adjust)
    return finish(a,out,t,cut,st)
if __name__=="__main__":
    root,out=map(Path,sys.argv[1:3])
    save(out/'earl.json',[repair(root,out,l)for l in (0,1)])
