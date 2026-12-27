"""Simplified Butler entrance lettering, patterned transom, painted bronze door
and opaque lites. All UV targets are in padding-checked gaps on existing maps."""
from guard8 import *
from butler_detail import K
from scipy.ndimage import maximum_filter
from PIL import ImageDraw
import shutil
def masks(W,H,kind):
    p=4;M=p*W;N=p*H
    im=Image.new('L',(M,N));d=ImageDraw.Draw(im)
    if kind=='name':
        glyph={'B':['060030414233034344453606'],'U':['000516364540'],
            'T':['0040','2026'],'L':['000646'],'E':['40000646','0333'],
            'R':['06003041423303','2346'],'I':['1030','2026','1636'],'A':['062046','1333'],
            'Y':['002340','2326']}
        for i,c in enumerate('BUTLER LIBRARY'):
            for seg in glyph.get(c,[]):
                v=[(int(M*(.5+(i-6.5)*.062+(int(x)-2)*.009)),int(N*(.287+.071*int(y))))for x,y in zip(seg[::2],seg[1::2])]
                d.line(v,fill=230,width=max(2,int(N*.041)),joint='curve')
    if kind=='transom':
        for x in range(0,M+N,39):
            d.line([(x,0),(x-N,N)],fill=206,width=6)
            d.line([(x-N,0),(x,N)],fill=206,width=6)
        d.rectangle([0,0,M-1,N-1],outline=249,width=15)
    if kind=='door':
        for i in range(2):
            for j in range(3):
                x=(.5*i+.076)*M;y=(.0625+.3125*j)*N
                d.rectangle([x,y,x+M*.348,y+N*.201],fill=205,outline=139,width=5)
        d.line([(M//2,0),(M//2,N-1)],fill=18,width=8)
    return np.array(im.resize((W,H),Image.Resampling.LANCZOS)).astype('f8')/255.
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
    for role,W,H,depth,cnt in [('name',248,40,25.10,2),('transom',144,32,24.80,2),('door',96,152,24.58,2)]:
        pad=10
        du,dv=(W+pad*2)//4,(H+pad*2)//4
        free=~maximum_filter(occ,size=(dv,du),mode='constant',cval=True)
        assert free.any(),role
        X,Y=np.argwhere(free)[0][::-1]
        x0,y0=X-du//2,Y-dv//2
        assert not occ[y0:y0+dv,x0:x0+du].any()
        occ[y0:y0+dv,x0:x0+du]=True
        x,y=x0*4+pad,y0*4+pad
        book[role]=dict(x=int(x),y=int(y),W=W,H=H)
        for l,(src,m,t,v,g,q) in charts.items():
            P=m.tri
            front=(m.n[:,1]<-.999)&(abs(P[:,:,0]).max(1)<2.09)
            loc=(abs(P[:,:,1]+depth)<.00004).all(1)&front
            if role=='name':loc&=np.abs(P[:,:,2].min(1)-4.80)<.00004
            if role=='transom':loc&=np.abs(P[:,:,2].min(1)-4.10)<.00004
            assert loc.sum()==cnt,(role,l,loc.sum())
            Z=P[loc][:,:,[0,2]]
            A=(Z-Z.min(1,keepdims=True))/np.ptp(Z,axis=1,keepdims=True)
            if not l:jobs[role]=(q[loc].mean(1),x,y,W,H,pad,masks(W,H,role))
            q[loc]=(A*[W,H]+[x,y])/S
            if role=='door' and not l:
                inside=front&(abs(P[:,:,1]+24.625)<.00004).all(1)
                assert inside.sum()==12
                B=P[inside][:,:,[0,2]]
                B=(B-[-1.15,.5])/[2.30,3.60]
                q[inside]=(B*[W,H]+[x,y])/S
    for l,(src,m,t,v,g,q) in charts.items():
        assert not unsafe(q).any()
        indexed(g,'LayerElementUV/UV','LayerElementUV/UVIndex',q)
        assert not tangent_data(g)
        write(t,v,dst/src.name)
    colors={'name':([194,183,157],[79,67,49]),'door':([88,66,46],[46,56,62]),'transom':([49,52,51],[143,115,78])}
    for key in ROLES:
        f=body/(charts[0][0].stem+'_'+key+'.png')
        rgb=np.array(Image.open(f))
        for label,(pts,x,y,W,H,pad,mask)in jobs.items():
            bg=np.median(sample(rgb,pts,key),axis=0)
            color=np.broadcast_to(bg,(H,W,len(bg))).copy()
            if key=='BaseColor':
                part,trim=map(np.asarray,colors[label])
                color[:,:,:3]=part+(trim-part)*mask[:,:,None]
                if label=='door':
                    c=abs(np.arange(W)+.5-W/2.)/W
                    knobs=(c[None,:]>.035)&(c[None,:]<.059)&(np.abs(np.arange(H)[:,None]/H-.62)<.055)
                    color[knobs,:3]=[187,157,103]
            if key=='Normal':
                dy,dx=np.gradient(mask)
                color[:,:,:3]=encode(128+np.stack([dx,-dy,np.ones_like(dx)*2],2)/np.sqrt(4+dx[:,:,None]**2+dy[:,:,None]**2)*127)
            rgb[S-y-H-pad:S-y+pad,x-pad:x+W+pad]=np.pad(encode(color),((pad,pad),(pad,pad),(0,0)),mode='edge')
        (dst/f.name).write_bytes(encode_png(f.read_bytes(),rgb))
    save(out/'stone.json',book)
if __name__=='__main__':stamp(*map(Path,sys.argv[1:5]))
