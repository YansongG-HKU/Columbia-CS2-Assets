"""Carve a simple HAMILTON label and three plain roundels in the existing
limestone material, separate the double doors. These are not replicas of
the original seals or exact lettering. No new images or materials."""
from guard8 import *
from hamilton_detail import K
from scipy.ndimage import maximum_filter
from PIL import ImageDraw
import shutil

def masks(W,H,kind):
    p=4
    im=Image.new('L',(W*p,H*p));d=ImageDraw.Draw(im)
    if kind=='band':
        # Plain narrow Roman capitals, dimensioned from the frieze.
        glyphs={'H':['0006','4046','0343'],'A':['062046','1343'],'M':['0600244046'],
          'I':['1030','2026','1636'],'L':['000646'],'T':['0040','2026'],
          'N':['06004640'],'O':['103041453616050110']}
        for i,c in enumerate('HAMILTON'):
            for seg in glyphs[c]:
                coords=[(int(p*((.5+(i-3.5)*.068)*W+(int(u)-2)*H*.088)),int(p*(.20+.10*int(v))*H)) for u,v in zip(seg[::2],seg[1::2])]
                d.line(coords,fill=235,width=max(2,int(H*p*.063)),joint='curve')
    elif kind=='seal':
        X,Y=W*p/2.,H*p/2.
        for a,h,s in [(.40,235,.029),(.34,170,.038),(.30,92,.026),(.243,112,.02)]:
            r=a*H*p;d.ellipse([X-r,Y-r,X+r,Y+r],outline=h,width=max(2,int(H*p*s)))
    else:
        X,Y=W*p/2.,H*p
        for i in range(2):
            for v in range(3):
                x,y=i*X,Y*(.0625+.3125*v)
                d.rectangle([x+.17*X,y,x+.83*X,y+.202*Y],fill=172,outline=240,width=4)
            d.line([X,0,X,Y],fill=255,width=9)
    return np.asarray(im.resize((W,H),Image.Resampling.LANCZOS)).astype(float)/255.
def stamp(root,guard,detail,out):
    S=4096
    dst=out/'edits'/K;dst.mkdir(parents=True)
    for f in (detail/'edits'/K).glob('*_*.fbx'):
        if f.name.endswith(('_Gls.fbx','_Win.fbx')):shutil.copyfile(f,dst/f.name)
    body=guard/'edits'/K
    charts={};uv=[]
    for l in [0,1]:
        src,m=fbx(root,K,l);raw=body/src.name
        t,v=parse_fbx.parse(str(raw));g=node(t,'Objects/Geometry');q=map_uv(g)
        assert np.array_equal(ids_array(g),m.t)
        charts[l]=src,m,t,v,g,q;uv.append(q)
    Q=np.concatenate(uv)
    occ=footprint(np.concatenate([Q,Q.astype('f2')]),S,4,10)
    jobs={};book={}
    for role,W,H,depth,cnt in [('band',768,40,5.05,2),('seal',160,88,5.059,6),('door',80,160,4.608,6)]:
        pad=12
        du,dv=(W+pad*2)//4,(H+pad*2)//4
        free=~maximum_filter(occ,size=(dv,du),mode='constant',cval=True)
        X,Y=np.argwhere(free)[0][::-1]
        x0,y0=X-du//2,Y-dv//2
        assert not occ[y0:y0+dv,x0:x0+du].any()
        occ[y0:y0+dv,x0:x0+du]=True
        x,y=x0*4+pad,y0*4+pad
        book[role]=dict(x=int(x),y=int(y),W=W,H=H)
        for l,(src,m,t,v,g,q) in charts.items():
            P=m.tri
            loc=(abs(P[:,:,1]+depth)<.00004).all(1)&(m.n[:,1]<-.999)
            if role=='band':loc&=P[:,:,2].min(1)>15.29
            if role=='door':loc&=(abs(P[:,:,0]).max(1)<4.4)&(P[:,:,2].min(1)<.69)
            assert loc.sum()==cnt,(role,l,loc.sum())
            Z=P[loc][:,:,[0,2]];A=(Z-Z.min(1,keepdims=True))/np.ptp(Z,axis=1,keepdims=True)
            if not l:jobs[role]=(q[loc].mean(1),x,y,W,H,pad,masks(W,H,role))
            q[loc]=(A*[W,H]+[x,y])/S
            if role=='door' and l==0:
                inside=(abs(P[:,:,1]+4.653)<.00004).all(1)&(m.n[:,1]<-.999)&(P[:,:,2].max(1)<4.29)&(abs(P[:,:,0]).max(1)<4.2)
                assert inside.sum()==36
                B=P[inside][:,:,[0,2]];B=(B-B.min(1,keepdims=True))/np.ptp(B,axis=1,keepdims=True)
                q[inside]=(B*[18,25]+[x+11,y+102])/S
    for l,(src,m,t,v,g,q) in charts.items():
        assert not unsafe(q).any()
        indexed(g,'LayerElementUV/UV','LayerElementUV/UVIndex',q)
        changed=np.any(abs(q-m.uv)>1.e-6,axis=(1,2))
        new=np.zeros_like(changed)
        for d in [5.05,5.059,4.608,4.653]:new|=(abs(m.tri[:,:,1]+d)<.00004).all(1)&(m.n[:,1]<-.999)&changed
        raw=field(g,'Vertices',3)[m.t[new]];n=normals(g)[new]
        for (key,old),b in zip(tangent_data(g),tangent_basis(raw,q[new],n)):
            T=field(g,key,3).reshape(-1,3,3)
            T[new]=b;replace(g,key,T)
        write(t,v,dst/src.name)
    for key in ROLES:
        f=body/(charts[0][0].stem+'_'+key+'.png')
        rgb=np.array(Image.open(f))
        for label,(pts,x,y,W,H,pad,mask)in jobs.items():
            bg=np.median(sample(rgb,pts,key),axis=0)
            color=np.broadcast_to(bg,(H,W,len(bg))).copy()
            if key=='BaseColor':
                tone=[102,53,38] if label=='door' else [196,187,169]
                color[:,:,:3]=np.array(tone)*(1.-mask[:,:,None]*(.50 if label=='door' else .63 if label=='band' else .42))
                if label=='door':
                    color[:,:,1:3]+=np.array([2,4])
                    c=abs(np.arange(W)+.5-W/2.)/W
                    knobs=(c[None,:]>.032)&(c[None,:]<.062)&(np.abs(np.arange(H)[:,None]/H-.62)<.036)
                    color[knobs,:3]=[187,147,79]
            if key=='Normal':
                dy,dx=np.gradient(mask)
                color[:,:,:3]=encode(128+np.stack([dx,-dy,np.ones_like(dx)*2],2)/np.sqrt(4+dx[:,:,None]**2+dy[:,:,None]**2)*127)
            rgb[S-y-H-pad:S-y+pad,x-pad:x+W+pad]=np.pad(encode(color),((pad,pad),(pad,pad),(0,0)),mode='edge')
        (dst/f.name).write_bytes(encode_png(f.read_bytes(),rgb))
    save(out/'stone.json',book)
if __name__=='__main__':stamp(*map(Path,sys.argv[1:5]))
