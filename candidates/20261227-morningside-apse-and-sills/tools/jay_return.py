"""Restore the two front beds and the six entrance stations on the
existing John Jay proxy. No speculative changes to the archived five-arch study."""
from pathlib import Path
import numpy as np,sys
from review import j,save
from loft import panel,footprint_ring
from planting import asset,link,layout,unsafe,normal
from rays import Mesh,points,bary,blend3
from PIL import Image
from palette import sample,encode
from texture_finish import encode_png
from uv_study import ROLES
K='Columbia/JohnJayHall'
def controls(root):
    a,b,c=[asset(root,K,i)for i in range(3)]
    d=[18653+4*i for i in range(6)]+[18927,18970,18975,18980]
    boxes=[]
    for key in d:
        v=b.tri[b.group(key)];u=a.tri[a.group(key+26496)]
        low=v.min((0,1));high=v.max((0,1))
        assert np.max(abs(u.min((0,1))-low))<.00003 and np.max(abs(u.max((0,1))-high))<.00003
        boxes.append(np.r_[low,high].round(4))
    steps=np.array(boxes[:6])[:,[3,1,5]]
    assert abs(steps-np.c_[3.60-np.arange(6)*.12,-15.3+np.arange(6)*.35,np.arange(1,7)*.16]).max()<.00002
    return b,c,d,np.array(boxes),steps
def seats(c):
    n=normal(c.tri)
    cut=c.group(12,36)
    ids=cut[(n[cut,2]<-.9999)&(abs(c.tri[cut,:,2]).max(1)<.0001)]
    assert len(ids)==4
    for t in c.tri[ids]:
        assert (abs(t[:,:2])<[31.98,15.98]).all()
    g=c.group(0);top=g[n[g,2]>.99]
    assert len(top)==2 and np.max(abs(c.tri[top,:,2]))<.00005
    assert len(np.unique(np.rint(c.tri[top].reshape(-1,3)*1000),axis=0))==4
    assert (abs(abs(c.tri[top,:,:2])-[32,16])<.0001).all()
    return ids
def geometry(boxes,steps):
    # Two-sided profile reaches the measured centre height at all six treads.
    # Keep the first and last vertical edges. Bake the four intermediate
    # risers over the incline, seated in the paving and the base wall.
    W,Y,H=steps.T;mid=(Y+np.r_[Y[1:],-13.22])*.5
    profile=np.array([[W[0],Y[0],-.011],[W[0],Y[0],H[0]],[W[0],mid[0],H[0]],
                    [W[4],mid[4],H[4]],[W[4],Y[5],H[4]],[W[5],Y[5],H[5]],[W[5],-13.204,H[5]]])
    profile[:,0]=np.interp(profile[:,1],[Y[0],-13.204],[W[0],W[-1]])
    entries=[]
    def add(name,t,dim,axis,label):
        entries.append([name,t,dim,axis,label])
    lo=profile*[-1,1,1];hi=profile
    for i in range(6):
        xyz=panel([lo[i],hi[i],hi[i+1],lo[i+1]])
        add('stair',xyz,27 if i==2 else 5,(0,2 if i in (0,4)else 1),i)
    for sign in (1,-1):
        bottom=np.r_[W[-1],profile[-1,1],-.011]*[sign,1,1]
        u=profile*[sign,1,1]
        # Side silhouette triangulated from the rear foot.
        t=np.array([[bottom,u[i+1],u[i]] for i in range(6)])
        if sign<0:t=t[:,::-1]
        assert (normal(t)[:,0]*sign>.4).all(),normal(t)
        add('cheek',t,6,(1,2),sign)
    for base in (6,8):
        low=boxes[base]
        x,y,_,X,Y,z=low
        assert z==.08 and boxes[base+1,-1]==.10
        square=np.array([[x,y],[X,y],[X,Y],[x,Y]])
        a=footprint_ring(square,-.011);b=footprint_ring(square,.1)
        add('bed',panel(b),49,(0,1),base)
        for face in link(a,b).reshape(-1,2,3,3):
            axis=abs(np.ptp(face[:,:,:2],axis=(0,1))).argmax()
            add('edge',face,2,(axis,2),base)
    assert sum(len(t)for _,t,*_ in entries)==44
    return entries
def project(m,g,axis,direction,coord):
    idx=m.group(g)
    idx=idx[normal(m.tri[idx])[:,axis]*direction>.99]
    assert len(idx)==2,(g,idx)
    cols=[c for c in range(3)if c!=axis]
    v=m.tri[idx][:,:,cols]
    p=np.clip(coord,v.min((0,1))+.00002,v.max((0,1))-.00002)
    weights=np.stack([bary(np.broadcast_to(t,(len(p),3,2)),p)for t in v])
    sel=np.argmax(weights.min(2),axis=0)
    w=weights[sel,np.arange(len(p))]
    assert w.min()>-.0001,w.min()
    return blend3(m.q[idx[sel]],w)
def material(entry,slot,S,data):
    m,d,boxes,steps=data
    role,xyz,size0,axes,tag=entry
    X,Y,size=slot;pad=max(5,min(size//3,round(.12*size)))
    extent=size-2*pad
    t=xyz[:,:,list(axes)]
    low=t.min((0,1));span=np.ptp(t,axis=(0,1))
    uv=((t-low)/span*extent+[X+pad,Y+pad])/S
    assert not unsafe(uv).any()
    vv,uu=np.mgrid[:size,:size]
    u=np.clip((np.c_[uu.ravel()+.5,size-.5-vv.ravel()]-pad)/extent,0.,1.)
    coords=low+u*span
    data=np.zeros_like(coords);riser=np.zeros(len(u),bool)
    if role=='bed':
        l=boxes[tag+1]
        green=np.all((coords>=l[:2])&(coords<=l[3:5]),axis=1)
        for i,q in enumerate([~green,green]):
            data[q]=project(m,d[tag+i],2,1,coords[q])
    elif role=='edge':
        x,y,z,U,V,Z=boxes[tag]
        data=project(m,d[tag],1,-1,np.c_[x+u[:,0]*(U-x),np.minimum(u[:,1]*Z,Z)])
    elif role=='cheek':
        data=project(m,d[5],0,tag,np.c_[coords[:,0],coords[:,1]])
    elif tag in (0,4):
        data=project(m,d[0 if tag==0 else 5],1,-1,coords)
    else:
        ids=np.searchsorted(steps[:,1],coords[:,1]+.00001,'right')-1
        assert ids.min()>=0 and ids.max()<6
        for i in np.unique(ids):
            where=ids==i
            data[where]=project(m,d[i],2,1,coords[where])
        if tag==2:
            z=np.argmin(abs(coords[:,1,None]-steps[1:5,1]),axis=1)+1
            rise=(coords[:,1]-steps[z,1])
            riser=abs(rise)<.052
            for i in range(1,5):
                w=(z==i)&riser
                if w.any():data[w]=project(m,d[i],1,-1,np.c_[coords[w,0],(rise[w]+.052)*.16/.104+steps[i-1,2]])
    return uv,data,riser,(X,S-Y-size,size)
def build(root,out):
    b,c,d,boxes,steps=controls(root)
    entries=geometry(boxes,steps)
    cut=seats(c)
    t=np.vstack([v for _,v,*_ in entries])
    preferred=np.zeros((len(entries),3,2))
    S=Image.open(c.f.parent/(c.stem+'_BaseColor.png')).size[0]
    preferred[:,1,0]=[e[2]/S for e in entries]
    slots=layout(np.delete(c.q,cut,axis=0),preferred,S,8,True)
    crops=[material(e,s,S,(b,d,boxes,steps))for e,s in zip(entries,slots)]
    q=np.concatenate([a for a,*_ in crops])
    assert not unsafe(q).any()
    assert not (out/'edits'/K).exists()
    info=c.write(out/'edits',cut,t,q)
    notes={}
    for role in ROLES:
        old=c.f.parent/(c.stem+'_'+role+'.png')
        src=np.asarray(Image.open(b.f.parent/(b.base+'_'+role+'.png')))
        img=np.array(Image.open(old))
        for (tag,_,_,_,which),(_,coords,riser,(x,y,s)) in zip(entries,crops):
            values=encode(sample(src,coords,role))
            if role=='Normal':
                values[:,:3]=[128,128,255]
                if tag=='stair'and which==2:
                    # Map the tread and riser directions to the ramp tangent frame.
                    dy=1.4;dz=.64;r=np.hypot(dy,dz)
                    values[~riser,:3]=[128,round(127.5*(1+dz/r)),round(127.5*(1+dy/r))]
                    values[riser,:3]=[128,round(127.5*(1-dy/r)),round(127.5*(1+dz/r))]
            if role=='BaseColor'and values.shape[1]>3:values[:,3]=255
            img[y:y+s,x:x+s]=values.reshape(s,s,-1)
        if np.array_equal(np.asarray(Image.open(old)),img):
            notes[role]=0;continue
        result=encode_png(old.read_bytes(),img)
        (out/'edits'/K/old.name).write_bytes(result)
        notes[role]=len(result)-old.stat().st_size
    save(out/'records'/(K+'.json'),dict(controls=boxes.tolist(),slots=slots.tolist(),delta=notes,cut=cut.tolist(),mesh=info,
        scope='Model-local grade only. Low edge .08 and planting .10 share a flush .10 m cap. Two real risers plus four projected risers on the distant tier.'))
    print(K,info['after'],notes,info['after_topology'])
if __name__=='__main__':build(*map(Path,sys.argv[1:3]))
