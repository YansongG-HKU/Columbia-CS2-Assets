"""Independent long-stair study, derived only from the current 3x5 package.
Work in the common local frame until the last whole-building +3 m translation.
The 22 risers, three-stage cheek walls and top lamps follow NPS and Columbia
descriptions. Run, storey offsets, cheek and lamp dimensions are estimates.
"""
from earl_detail import K,Path,sys,save,eq
from surface import Asset,normal,flat,norm
from morningside_shell import prism,box,link,footprint_ring
from review import j
from guard8 import unsafe
import numpy as np
Y0=-26.
Y1=-16.70
H=.153
Y=(Y1-Y0)/22.
X=4.74
U=5.78
C=(U+X)/2.
POST=-18.28
WALL=[(0,7,1.72),(7,15,2.94),(15,22,4.08)]
SCALE=(34.816-22*H)/(33.4-1.6)
def altitude(v):
    return np.where(v<1.6,v*22.*H/1.6,22.*H+(v-1.6)*SCALE)
def raised(t):
    q=t.copy()
    q[:,:,2]=altitude(t[:,:,2])
    return q
def lamp(v):
    q=v.copy()
    q[:,:,0]-=np.sign(q[:,:,0])*(6.2-C)
    q[:,:,1]+=POST+18.9
    q[:,:,2]+=WALL[-1][-1]
    return q
def flight(cap=True):
    # The 22 treads form one continuous run with one sole and rear.
    profile=[(Y0,0.)]
    for i in range(22):profile.extend([(Y0+Y*i,H*(i+1)),(Y0+Y*(i+1),H*(i+1))])
    profile.append((Y1,0.))
    return prism(profile,0,-X,X,(cap,cap))
def cheeks(s,details):
    q=[]
    x,u=sorted([s*U,s*X])
    profile=[(Y0,0.)]
    for a,b,z in WALL:profile.extend([(Y0+Y*a,z),(Y0+Y*b,z)])
    profile.append((Y1,0.))
    q.append(prism(profile,0,x,u))
    if details:
        for a,b,z in WALL:
            # Overhanging stone lip, ending at both vertical returns. The
            # original lamp foot bears directly on the level top of the wall.
            y=Y0+a*Y
            h=Y0+b*Y
            q.append(box(x-.062,u+.062,y-.052,h-.006,z-.168,z-.054))
    return q
def stone(a,donors,T):
    # Subdivide the existing granite palette only. UV projection follows
    # the direction and orientation of the corresponding original faces.
    signs=normal(T)
    S=a.tri[donors];A=normal(S)
    U=np.empty(T.shape[:2]+(2,))
    for ax in range(3):
        uv=[v for v in range(3) if v!=ax]
        for side in [-1,1]:
            sel=signs[:,ax]*side>.99999
            if not sel.any():continue
            # The former 0.2 m strips are too narrow for the 22 side
            # triangles at FP16. Use protected subrectangles on the full
            # granite upper panel of the plinth for the side-facing surfaces.
            if ax==0:
                pl=a.groups[0];tpl=a.tri[pl]
                pic=a.q[pl[normal(tpl)[:,2]>.9999]]
                lo=pic.min((0,1))+.0005;hi=pic.max((0,1))-.0005
                assert np.ptp(pic[:,:,0])>.02
                dst=T[sel][:,:,uv]
                xy=(dst-dst.min((0,1)))/np.ptp(dst,axis=(0,1))
                if side<0:xy[:,:,0]=1-xy[:,:,0]
                U[sel]=lo+xy*(hi-lo)
                continue
            old=(A[:,ax]*side)>.9999
            v=S[old][:,:,uv];q=a.q[donors[old]]
            lo=v.min((0,1));hi=v.max((0,1))
            st=(v-lo)/(hi-lo)
            # The donor can have independent islands for its two triangles
            # after the UV guard. Use the intact face when available.
            D=np.c_[st.reshape(-1,2),np.ones(6)]
            L=np.linalg.lstsq(D,q.reshape(-1,2),rcond=None)[0]
            assert np.max(abs(D@L-q.reshape(-1,2)))<.000001, (ax,side)
            dst=T[sel][:,:,uv]
            if ax in (1,2):
                plane=T[sel][:,0,ax]
                for depth in np.unique(plane):
                    m=plane==depth
                    a0=dst[m].min((0,1));a1=dst[m].max((0,1))
                    U[np.flatnonzero(sel)[m]]=((dst[m]-a0)/(a1-a0))@L[:2]+L[2]
                continue
    assert np.max(abs(abs(signs).max(1)-1.))<.00001
    assert not unsafe(U).any(),int(unsafe(U).sum())
    return U
def edit(root,out,l,s):
    a=Asset(root/'staged',root/'cache',K,j(root/'index.json')[K]['base'],l,s)
    keep=np.ones(len(a.t),bool)
    t=raised(a.tri);n=a.n.copy()
    below=a.tri[:,:,2].max(1)<=1.60001
    above=a.tri[:,:,2].min(1)>=1.59999
    n[above,:,2]/=SCALE;n[below&~above,:,2]*=1.6/(22*H)
    n=norm(n)
    xform=~(below|above)
    if xform.any():n[xform]=flat(t[xform])
    lamps=rings=0
    steps=[]
    for i,g in a.groups.items():
        v=a.tri[g];x,y,z=v.min((0,1));u,b,h=v.max((0,1));w=u-x
        if y< -16.84 and h<4.:
            if w>9.5 and h<=1.60001:
                steps.append((h,g));keep[g]=False
                continue
            if h<.083 and w>4.9:
                t[g]=v;rings+=1
            else:
                assert -19.30<y<-18.5 and w<.75,(i,y,w)
                t[g]=lamp(v);lamps+=1
            n[g]=a.n[g]
    # Force equal boundary coordinates after f32 import of the old platform.
    y=t[:,:,1];y[eq(y,Y1)]=Y1
    T=[t[keep]];N=[n[keep]];M=[a.q[keep]]
    if not s:
        assert len(steps)==8 and rings==2 and lamps>0
        d=np.asarray(sorted(steps,key=lambda x:x[0])[0][1])
        # Share a granite strip, without changing any of the original PNGs.
        for item in [flight(),*cheeks(-1,True),*cheeks(1,True)]:
            T.append(item);N.append(flat(item));M.append(stone(a,d,item))
    else:
        if s=='_Gls':assert lamps==2
        else:assert lamps==0
    allv=np.concatenate(T);allv[:,:,1]+=3.
    return dict(layer=s,level=l,relocated_lamp_components=lamps,retained_borders=rings,
             mesh=a.write(out/'edits',np.arange(len(keep)),allv,np.concatenate(M),np.concatenate(N),eps=1.e-7))
if __name__=='__main__':
    root,out=map(Path,sys.argv[1:3])
    save(out/'entry.json',[edit(root,out,l,s) for l in [0,1]for s in ["","_Win","_Gls"]])
