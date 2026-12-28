// Local FBX measurements in metres. Inputs must match the recorded complete file hashes.
// Read-only. Run on the reference tree and the extracted trial tree.
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
import {inflateSync,deflateSync} from 'node:zlib'
const shaFile=d=>createHash('sha256').update(d).digest('hex')
const zblock=(d,n)=>new Uint8Array(inflateSync(d,{maxOutputLength:n}))
const loadData=file=>new Uint8Array(readFileSync(file))
const assert=(x,t="invalid FBX")=>{if(!x)throw Error(String(t))}
const root=process.argv.slice(2)
if(root.length!==3||!/^[a-zA-Z0-9_]+$/.test(root[2]))throw Error('node measure.mjs ORIGINAL_ROOT TRIAL_ROOT ASSET')
const report=JSON.parse(readFileSync(new URL('./evidence/'+root[2]+'.json',import.meta.url),'utf8'))

const u16=(d,i)=>d[i]|d[i+1]<<8
const u32=(d,i)=>(u16(d,i)|u16(d,i+2)<<16)>>>0
const str=(d,i,n)=>String.fromCharCode(...d.subarray(i,i+n))

function readFBX(d,fields=null){let outfields=[];
  assert(str(d,0,18)==="Kaydara FBX Binary","not an FBX")
  const version=u32(d,23),wide=version>=7500,nt=wide?25:13
  let view=new DataView(d.buffer,d.byteOffset,d.byteLength),pos=27
  function word(){let q=u32(d,pos);pos+=4;return q}
  function big(){let l=word();return wide?l+word()*4294967296:l}
  function advance(n){let h=pos;pos+=n;assert(pos<=d.length);return h}
  function prop(){
    const k=String.fromCharCode(d[pos++]);
    switch(k){
     case 'Y':return view.getInt16(advance(2),true)
     case 'I':return view.getInt32(advance(4),true)
     case 'F':return view.getFloat32(advance(4),true)
     case 'D':return view.getFloat64(advance(8),true)
     case 'C':return d[pos++]
     case 'L':return view.getBigInt64(advance(8),true).toString()
     case 'R':case 'S':{
      let n=word(),at=advance(n);return k==='S'&&n<64000?str(d,at,n):d.subarray(at,at+n)
     }
     default:{
       let width={f:4,i:4,d:8,l:8,b:1,c:1}[k];assert(width,'unsupported FBX type '+k)
       let n=word(),method=word(),size=word(),at=advance(size),data=d.subarray(at,at+size)
       assert(method===0||method===1)
       let r=method?(fields?fields.get(at):zblock(data,n*width)):data.slice()
       if(method)outfields.push({begin:at,end:at+size,bytes:r})
       assert(r.length===n*width)
       return new ({f:Float32Array,d:Float64Array,i:Int32Array,l:BigInt64Array,b:Uint8Array,c:Uint8Array}[k])(r.buffer)
     }
    }
  }
  function parse(depth){
    assert(depth<45)
    let begin=pos,end=big(),count=big(),bytes=big(),ln=d[pos++]
    if(!end)return
    assert(end<=d.length&&end>=begin+nt&&count<1500000)
    let name=str(d,advance(ln),ln),p=pos,props=[],nodes=[]
    for(let i=0;i<count;i++)props.push(prop())
    assert(pos===p+bytes,'property bytes')
    while(pos<end){let node=parse(depth+1);if(!node)break;nodes.push(node)}
    assert(pos===end,'node size')
    return {name,nodes,props,begin,end}
  }
  let nodes=[];while(pos+nt<=d.length){let x=parse(0);if(!x)break;nodes.push(x)}
  if(fields)assert(outfields.length===fields.size);return {version,nodes,outfields}
}
const node=(root,path)=>path.split('/').reduce((z,n)=>z?.nodes.find(t=>t.name===n),root)
const val=(root,path)=>node(root,path)?.props[0]
function readMesh(data,fields=null){
 const doc=readFBX(data,fields),ob=node(doc,'Objects'),G=ob.nodes.filter(q=>q.name==='Geometry'&&q.props[2]==='Mesh')
 assert(G.length>0,'no mesh')
 return G.map(g=>{
  let p=val(g,'Vertices'),t=val(g,'PolygonVertexIndex').slice()
  const spacing=3
  assert((t.length%3)===0&&p.length%3===0,'not a triangle mesh')
  for(let i=0;i<t.length;i++){
   assert((t[i]<0)===(i%3===2),'nontriangle')
   t[i]=t[i]<0?~t[i]:t[i];assert(t[i]*3<p.length)
  }
  let uv=node(g,'LayerElementUV'),coord=val(uv,'UV'),idx=val(uv,'UVIndex')
  assert(val(uv,'MappingInformationType')==='ByPolygonVertex'&&idx?.length===t.length,'UV domain')
  let q=new Float64Array(t.length*2);for(let i=0;i<idx.length;i++){q[2*i]=coord[2*idx[i]];q[2*i+1]=coord[2*idx[i]+1]}
  let m=ob.nodes.find(v=>v.name==='Model'&&v.props[2]==='Mesh')
  const props=x=>Object.fromEntries((node(x,'Properties70')?.nodes||[]).filter(n=>n.name==='P').map(v=>[v.props[0],v.props.slice(4)]))
  let tr=props(m),settings=props(node(doc,'GlobalSettings'))
  return {doc,g,p,t,q,tr,settings,idx}
 })
}

function limits(p,stride=3){
 let lo=new Array(stride).fill(Infinity),hi=new Array(stride).fill(-Infinity)
 for(let i=0;i<p.length;i++) {
   const j=i%stride,v=p[i];if(v<lo[j])lo[j]=v;if(v>hi[j])hi[j]=v
 }return [lo,hi]
}
const add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),plus=(a,b,s)=>a.map((v,i)=>v+b[i]*s)
const mul=(a,u)=>a.map(v=>v*u),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),cross=([x,y,z],[u,v,w])=>[y*w-z*v,z*u-x*w,x*v-y*u]
const unit=a=>mul(a,1/Math.max(1e-30,Math.hypot(...a))),nd=(a,n=5)=>a.map(v=>+v.toFixed(n))
const idx3=(p,i)=>[p[3*i],p[3*i+1],p[3*i+2]]
const tableF=(input,step)=>Array.from({length:input.length/step},(_,i)=>Array.from(input.slice(i*step,i*step+step)))
function planes(m){
 if(m.faces)return m.faces
 let {p,t,q}=m
 let faces=[]
 for(let i=0;i<t.length;i+=3){
  let v=idx3(t,i/3),xyz=v.map(x=>idx3(p,x)),[a,b,c]=xyz,d=cross(sub(b,a),sub(c,a)),N=unit(d)
  faces.push({f:i/3,v,xyz,n:N,area:Math.hypot(...d)*.5,w:dot(N,a),uv:tableF(q.subarray(i*2,i*2+6),2)})
 }
 m.faces=faces;return faces
}
function aggregates(input,f,dec=4){
 let bins={}
 for(let el of input){let k=f(el),key=k instanceof Array?nd(k,dec).join(','):k;(bins[key]??=[]).push(el)}
 return Object.entries(bins).map(([k,arr])=>({k,arr,area:arr.reduce((s,w)=>s+w.area,0),count:arr.length,first:arr[0].f}))
}
function groupFaces(m,eps=.00005,byPosition=true){
 const mp=new Map,connections=[],parent=[]
 function root(i){let x=i;while(parent[x]!==x)x=parent[x];while(i!==x){let a=parent[i];parent[i]=x;i=a}return x}
 const data=planes(m)
 for(let {f,v,xyz}of data){
   parent[f]=f
   for(let i=0;i<3;i++){
    let k=byPosition?xyz[i].map(v=>Math.round(v/eps)).join(','):v[i]
    if(!mp.has(k))mp.set(k,f)
    else {let a=root(f),b=root(mp.get(k));if(a!==b)parent[Math.max(a,b)]=Math.min(a,b)}
   }
 }
 return aggregates(data,a=>root(a.f)).sort((a,b)=>a.first-b.first)
}
function bbox(group){return limits(group.arr.flatMap(f=>f.xyz.flat())).map(v=>nd(v,4))}

function quant(a,prob=[0,.05,.5,.95,1],dec=5){
 let p=Array.from(a).filter(x=>Number.isFinite(x)).sort((a,b)=>a-b)
 return p.length?nd(prob.map(x=>p[Math.min(p.length-1,Math.round((p.length-1)*x))]),dec):[]
}
function scene32(m,leaf=8){
 if(m.scene32)return m.scene32
 const all=planes(m),N=all.length
 if(!N)throw Error("empty mesh")
 const C=new Float64Array(N*3),T=new Float64Array(N*12)
 for(let [i,f]of all.entries()){
    let [a,b,c]=f.xyz
    for(let k=0;k<3;k++){
      C[3*i+k]=(a[k]+b[k]+c[k])/3
      T[12*i+k]=a[k];T[12*i+k+3]=b[k]-a[k];T[12*i+k+6]=c[k]-a[k];T[12*i+k+9]=f.n[k]
    }
 }
 let lo=new Float64Array(N*6),hi=new Float64Array(N*6)
 let perm=Int32Array.from({length:N},(_,i)=>i),bounds=new Int32Array(N*4),kids=new Int32Array(N*4)
 let serial=0
 function construct(a,b){
    let root=serial++,base=3*root
    let axis=0,max=-1
    for(let k=0;k<3;k++){
      let u=Infinity,v=-Infinity,m=Infinity,p=-Infinity
      for(let i=a;i<b;i++){
        let j=perm[i]*12+k,d=T[j],x=C[3*perm[i]+k]
        u=Math.min(d,d+T[j+3],d+T[j+6],u)
        v=Math.max(d,d+T[j+3],d+T[j+6],v)
        if(x<m)m=x;if(x>p)p=x
      }
      lo[base+k]=u-1e-8;hi[base+k]=v+1e-8
      if(p-m>max){axis=k;max=p-m}
    }
    bounds[root*2]=a;bounds[root*2+1]=b
    if(b-a>leaf&&max>1e-8){
       perm.subarray(a,b).sort((i,j)=>C[3*i+axis]-C[3*j+axis])
       const mid=(a+b)>>1
       kids[root*2]=construct(a,mid)
       kids[root*2+1]=construct(mid,b)
    }
    return root
 }
 construct(0,N)
 const stack=new Int32Array(64)
 function intersect(p,n,cap=Infinity,test=null,lb=0){
   const [x,y,z]=p,[dx,dy,dz]=n
   const X=dx?1/dx:1e30,Y=dy?1/dy:1e30,Z=dz?1/dz:1e30
   let end=1;stack[0]=0
   let d=cap,sel=-1,u=0,v=0
   while(end){
     let root=stack[--end],b=3*root
     let a=(lo[b]-x)*X,s=(hi[b]-x)*X,r=(lo[b+1]-y)*Y,h=(hi[b+1]-y)*Y,c=(lo[b+2]-z)*Z,j=(hi[b+2]-z)*Z
     let enter=Math.max(lb,Math.min(a,s),Math.min(r,h),Math.min(c,j))
     if(enter>Math.min(d,Math.max(a,s),Math.max(r,h),Math.max(c,j)))continue
     if(kids[root*2]){
        stack[end++]=kids[root*2];stack[end++]=kids[root*2+1];continue
     }
     const lim=bounds[2*root+1]
     for(let ii=bounds[2*root];ii<lim;ii++){
        let i=perm[ii],t=12*i
        let A=T[t+3],B=T[t+4],C=T[t+5],U=T[t+6],V=T[t+7],W=T[t+8]
        let e=dy*W-dz*V,f=dz*U-dx*W,g=dx*V-dy*U
        let det=A*e+B*f+C*g
        if(Math.abs(det)<1e-14)continue
        let px=x-T[t],py=y-T[t+1],pz=z-T[t+2]
        let aa=(px*e+py*f+pz*g)/det
        if(aa< -1e-9||aa>1+1e-9)continue
        let qx=py*C-pz*B,qy=pz*A-px*C,qz=px*B-py*A
        let bb=(dx*qx+dy*qy+dz*qz)/det
        if(bb< -1e-9||aa+bb>1+1e-9)continue
        let dd=(U*qx+V*qy+W*qz)/det
        if(dd>=lb&&dd<d&&(!test||test(all[i],aa,bb,dd))){
          d=dd;u=aa;v=bb;sel=i
        }
     }
   }
   return sel===-1?{i:-1,d:Infinity}:{i:sel,d,u,v,f:all[sel]}
 }
 function closest(p,n,cap=2.,angle=.85,eps=.00015){
   let best={i:-1,d:Infinity}
   for(let sign of [1,-1]){
      let h=intersect(plus(p,n,-eps*sign),mul(n,sign),cap+eps)
      if(h.i<0||dot(h.f.n,n)<=angle)continue
      let d=(h.d-eps)*sign;if(Math.abs(d)<Math.min(Math.abs(best.d),cap))best={...h,d}
   }
   return best
 }
 return m.scene32={intersect,closest}
}

function oriented33(m) {
 let [a,b]=limits(m.p),[A,B]=m.ref.bounds,pa=[0,1,2]
 let angles=m.tr['Lcl Rotation']||[0,0,0],units=m.settings.UnitScaleFactor[0]
 let S=m.tr['Lcl Scaling']||[1,1,1]
 assert(Math.abs(angles[1])+Math.abs(angles[2])<.00005&&Math.abs(angles[0]/90-Math.round(angles[0]/90))<.000005,'rotation')
 assert(S.every(r=>Math.abs(r*units/100-1)<1e-5)&&(!m.tr['Lcl Translation']||m.tr['Lcl Translation'].every(x=>Math.abs(x)<1e-5)),'scale or offset')
 assert([m.settings.UpAxis,m.settings.FrontAxis,m.settings.CoordAxis,m.settings.UpAxisSign,m.settings.FrontAxisSign,m.settings.CoordAxisSign].join(',')==='1,2,0,1,1,1','axis')
 let goal=([[0,1,2,1,1,1],[0,2,1,1,-1,1],[0,1,2,1,-1,-1],[0,2,1,1,1,-1]])[(Math.round(angles[0]/90)+5)%4]
 let best,score=Infinity,N=0;for(let p of [[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]]){
   let o=p.indexOf(0),parity=p[(o+1)%3]===1?1:-1
   for(let x of [1,-1])for(let y of [1,-1]){
     let sign=[x,y,x*y*parity],err=Math.max(...pa.flatMap(i=>[Math.abs((sign[i]<0?-b[p[i]]:a[p[i]])-A[i]),Math.abs((sign[i]<0?-a[p[i]]:b[p[i]])-B[i])]))
     if(err<.00008)N++
     if(String([...p,...sign])===String(goal)){best={p,sign,err};score=err}
   }
 }
 assert(score<.00008,'axes '+m.f+' '+[a,b,A,B,score]);
 let {p,sign}=best
 let trans=a=>[sign[0]*a[p[0]],sign[1]*a[p[1]],sign[2]*a[p[2]]]
 best.N=N;best.tr=[m.tr['Lcl Rotation'],m.tr['Lcl Scaling'],m.settings.UnitScaleFactor]
 m.axis=best
 if(String(p)!=='0,1,2'||String(sign)!=='1,1,1'){
   let pos=new Float64Array(m.p.length)
   for(let j=0;j<pos.length;j+=3)pos.set(trans([m.p[j],m.p[j+1],m.p[j+2]]),j)
   m.raw=m.p;m.p=pos;delete m.faces
 }
 return m
}

function forward33(m,p){let a=m.axis;return [0,1,2].map(j=>p[a.p[j]]*a.sign[j])}

const ar=([a,b,c])=>(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
const rayBlend32=(p,u,v)=>p[0].map((t,j)=>t+u*(p[1][j]-t)+v*(p[2][j]-t))
function geoaudit33(m){
 let fs=planes(m),a=val(m.g,'LayerElementNormal/Normals'),b=val(m.g,'LayerElementNormal/NormalsIndex'),t=val(m.g,'LayerElementTangent/Tangents'),w=val(m.g,'LayerElementBinormal/Binormals')
 let areas=[],dnormal=[],used=new Set(),duplicates=0,edge=new Map(),edges=new Map(),z=0,flat=0,prec=[{zero:0,tiny:0,flips:0},{zero:0,tiny:0,flips:0}]
 let err=0,ndiff=0
 for(let g of fs){
  let id=g.xyz.map(p=>nd(p,6).join(',')).sort().join('~');if(used.has(id))duplicates++;used.add(id)
  areas.push(g.area)
  for(let k=0;k<3;k++){
    let j=g.f*3+k,n=idx3(a,b[j]);dnormal.push(dot(g.n,forward33(m,n)))
    if(t){
      let h=idx3(t,j),y=idx3(w,j)
      let max=Math.max(...[n,h,y].map(p=>Math.abs(Math.hypot(...p)-1)),Math.abs(dot(h,n)),Math.abs(dot(y,n)),Math.abs(dot(h,y)))
      err=Math.max(max,err);if(max>.001)ndiff++
    }
    let x=g.v[k],v=g.v[(k+1)%3],key=x<v?x+'/'+v:v+'/'+x
    if(!edge.has(key))edge.set(key,[])
    edge.get(key).push(x<v?1:-1)
    let c=nd(g.xyz[k],5).join(','),d=nd(g.xyz[(k+1)%3],5).join(','),key2=c<d?c+'/'+d:d+'/'+c
    if(!edges.has(key2))edges.set(key2,[])
    edges.get(key2).push(c<d?1:-1)
  }
  let s=ar(g.uv)
  ;[Math.fround,Math.f16round].forEach((fn,i)=>{let p=prec[i],x=ar(g.uv.map(q=>q.map(fn)));if(x===0)p.zero++;if(Math.abs(x)<=2e-9)p.tiny++;if(x*s<0)p.flips++})
 }
 let topo=d=>{let v=[...d.values()];return [d.size,v.filter(r=>r.length===1).length,v.filter(r=>r.length>2).length,v.filter(r=>r.length===2&&r[0]===r[1]).length]}
 assert(edge.size===val(m.g,'Edges').length)
 return {name:m.f,sha256:m.sha,bytes:m.bytes.length,version:m.doc.version,units_cm:m.settings.UnitScaleFactor[0],triangles:fs.length,vertices:m.p.length/3,bounds_m:limits(m.p).map(r=>nd(r,6)),area_m2:quant(areas,[0,.5,1],9),normal_dot:quant(dnormal,[0,.05,.5,1],6),duplicates,edges:topo(edge),geometric_edges:topo(edges),uv:prec,uv_sha256:shaFile(new Uint8Array(new Float32Array(m.q).buffer)),basis_1e3:ndiff,basis_max:+err.toFixed(8)}
}

function face33(m,f){
 let r=typeof f==='number'?planes(m)[f]:f,a=val(m.g,'LayerElementNormal/Normals'),b=val(m.g,'LayerElementNormal/NormalsIndex')
 return {xyz:r.xyz,uv:r.uv,v:r.v,nrm:[0,1,2].map(i=>forward33(m,idx3(a,b[r.f*3+i]))),orig:r.f}
}

function camera34({az=0,el=0,origin,w,h,W=460,H=310}){
 let a=az*Math.PI/180,e=el*Math.PI/180,view=[Math.sin(a)*Math.cos(e),-Math.cos(a)*Math.cos(e),Math.sin(e)],x=[Math.cos(a),Math.sin(a),0],y=cross(view,x)
 return {az,el,origin,w,h:h||w*H/W,W,H,x,y,view}
}
function raster34(m,camera,opt={}){
 let {W,H,origin,x,y,view,w,h}=camera,off=opt.off||[.421,.637],count=W*H,depth=opt.depth||new Float64Array(count).fill(-Infinity),ids=opt.ids||new Int32Array(count).fill(-1)
 let U=opt.uv&&new Float32Array(count),V=opt.uv&&new Float32Array(count),dir=opt.front?1:-1
 for(let f of planes(m)){
    if(opt.keep&&!opt.keep(f)||dir>0&&dot(f.n,view)<=1.e-9)continue
    let [p,q,r]=f.xyz,loc=sub(p,origin),e1=sub(q,p),e2=sub(r,p)
    let ox=(dot(loc,x)/w+.5)*W-off[0],oy=(dot(loc,y)/h+.5)*H-off[1],ax=dot(e1,x)*W/w,ay=dot(e1,y)*H/h,bx=dot(e2,x)*W/w,by=dot(e2,y)*H/h,det=ax*by-ay*bx
    if(Math.abs(det)<1.e-10)continue
    let z0=dot(loc,view),az=dot(e1,view),bz=dot(e2,view)
    let i0=Math.max(0,Math.ceil(ox+Math.min(0,ax,bx)-1.e-7)),i1=Math.min(W-1,Math.floor(ox+Math.max(0,ax,bx)+1.e-7)),j0=Math.max(0,Math.ceil(oy+Math.min(0,ay,by)-1.e-7)),j1=Math.min(H-1,Math.floor(oy+Math.max(0,ay,by)+1.e-7))
    let id=f.f,u0=f.uv[0][0],v0=f.uv[0][1],du=f.uv[1][0]-u0,dv=f.uv[1][1]-v0,eu=f.uv[2][0]-u0,ev=f.uv[2][1]-v0
    for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){
      let u=((i-ox)*by-(j-oy)*bx)/det,v=(ax*(j-oy)-ay*(i-ox))/det
      if(u< -1.e-8||v< -1.e-8||u+v>1.00000001)continue
      let z=z0+u*az+v*bz,k=i+W*j
      if(z<=depth[k])continue
      depth[k]=z;ids[k]=id
      if(U){U[k]=u0+u*du+v*eu;V[k]=v0+u*dv+v*ev}
    }
 }
 return {depth,ids,U,V,W,H}
}

function clipSigned34(t){
 let s=0;for(let i=0,j=t.length-1;i<t.length;j=i++)s+=t[j][0]*t[i][1]-t[j][1]*t[i][0]
 return s*.5
}
function overlap34(f,g){
 let p=f,sign=Math.sign(ar(g))
 for(let i=0;i<3;i++){
   let a=g[i],b=g[(i+1)%3],out=[]
   for(let j=0;j<p.length;j++){
    let x=p[j],y=p[(j+1)%p.length],dx=ar([a,b,x])*sign,dy=ar([a,b,y])*sign
    if(dx>=0)out.push(x)
    if((dx<0)!==(dy<0))out.push(plus(x,sub(y,x),dx/(dx-dy)))
   }
   p=out
 }
 return Math.abs(clipSigned34(p))
}
function overlapReport34(m,start=0){
 let report={}
 for(let [k,fn]of [['f32',Math.fround],['f16',Math.f16round]]){
  let faces=planes(m).map(g=>{let q=g.uv.map(p=>p.map(fn)),[a,b]=limits(q.flat(),2);return {id:g.f,q,a,b}}).sort((a,b)=>a.a[0]-b.a[0])
  let count=0,max=0,pairs=[]
  for(let i=0;i<faces.length;i++){
    let a=faces[i]
    for(let j=i+1;j<faces.length&&faces[j].a[0]<a.b[0];j++){
       let b=faces[j];if(b.a[1]>=a.b[1]||a.a[1]>=b.b[1]||Math.max(a.id,b.id)<start)continue
       let v=overlap34(a.q,b.q)
       if(v>1e-9){count++;if(v>max)max=v;if(pairs.length<6)pairs.push([a.id,b.id,+v.toFixed(10)])}
    }
  }
  report[k]={count,largest:max,pairs}
 }
 return report
}

function images34(m) {
 let refs=new Set()
 function walk(n){
   for(let s of n.props||[])if(typeof s==='string'&&s.toLowerCase().endsWith('.png')){assert(!s.includes('\\')&&!s.includes('/'),'absolute image');refs.add(s)}
   for(let v of n.nodes||[])walk(v)
 }
 walk(m.doc);return [...refs].sort()
}

function check35(x,y,where='comparison'){
 if(typeof x==='number'&&typeof y==='number'){
    assert(Number.isFinite(x)&&Number.isFinite(y)&&Math.abs(x-y)<=1e-7,where)
 }else if(x&&typeof x==='object'){
    assert(y&&Object.keys(x).length===Object.keys(y).length,where)
    for(let [k,v]of Object.entries(x))check35(v,y[k],where+'/'+k)
 }else assert(x===y,where)
}
function compute35(m,w,cam){
 let r=raster34(m,cam,{front:true}),b=raster34(w,cam,{front:true})
 return {body:r,windows:b}
}
function screen35(a,b,window){
 let ca=0,cb=0,both=0,depth=0,n=0,area=0
 let p=a.body.depth,q=b.body.depth,r=a.windows.depth,s=b.windows.depth
 for(let j=0;j<p.length;j++){
    let x=window?r[j]>p[j]+.00075:p[j]>-Infinity
    let y=window?s[j]>q[j]+.00075:q[j]>-Infinity
    if(x)ca++
    if(y)cb++
    if(x&&y){
       both++;let d=Math.abs(window?r[j]-s[j]:p[j]-q[j])
       depth+=d;if(d>.05)n++;if(d>1)area++
    }
 }
 return {ref:ca,other:cb,common:both,iou:ca+cb?+(both/(ca+cb-both)).toFixed(7):null,
     mean_abs_m:both?+(depth/both).toFixed(6):null,gt_5cm:n,gt_1m:area}
}
function compareViews35(mid,prior,trial,mw,pw,tw,cams){
 let rows=[]
 for(let c of cams){
   let cam=camera34(c),x=compute35(mid,mw,cam),y=compute35(prior,pw,cam),z=compute35(trial,tw,cam)
   let diffs=layer=>[screen35(x,y,layer),screen35(x,z,layer)]
   rows.push({cam:c,body:diffs(false),window:diffs(true),window_repeat:screen35(y,z,true)})
 }
 return rows
}
function p35(s){return {lo:s.length?Math.min(...s):null,median:quant(s,[.5])[0]??null,mean:s.length?+(s.reduce((x,y)=>x+y,0)/s.length).toFixed(6):null}}
function summarizeViews35(rows){
 return Object.fromEntries(['body','window'].map(k=>[k,[0,1].map(j=>p35(rows.map(v=>v[k][j].iou).filter(x=>x!=null)))]))
}
function views35(config,mid,prior,trial,mw,pw,tw){
 let {origin,w,W,H,rings,locals}=config
 let standard=rings.flatMap(el=>Array.from({length:8},(_,j)=>({az:j*45,el,origin,w,W,H})))
 let data=compareViews35(mid,prior,trial,mw,pw,tw,[...standard,...locals])
 return {standard:summarizeViews35(data.slice(0,standard.length)),locals:summarizeViews35(data.slice(standard.length)),rows:data}
}
function link32(xs){let out=new Uint8Array(xs.reduce((s,x)=>s+x.length,0)),n=0;for(let x of xs){out.set(x,n);n+=x.length}return out}

function crc32(d){let q=0xffffffff,b=new Uint32Array(256);for(let i=0;i<256;i++){let x=i;for(let k=0;k<8;k++)x=x&1?(x>>>1)^0xedb88320:x>>>1;b[i]=x}for(let i=0;i<d.length;i++)q=(q>>>8)^b[(q^d[i])&255];return (q^0xffffffff)>>>0}

function chunks34(d){
 let view=new DataView(d.buffer,d.byteOffset,d.byteLength),v=[],beg=d.length,end=0
 for(let i=8;i<d.length;){
   let n=view.getUint32(i),k=str(d,i+4,4);assert(n+i+12<=d.length&&view.getUint32(i+8+n)===crc32(d.subarray(i+4,i+8+n)))
   if(k==='IDAT'){if(!v.length)beg=i;end=i+12+n;v.push(d.slice(i+8,i+8+n))}
   i+=12+n
 }
 return {a:d.subarray(0,beg),b:d.subarray(end),z:link32(v),W:view.getUint32(16),H:view.getUint32(20),c:({2:3,6:4})[d[25]]}
}

function png34(d){
 let {W,H,c,z}=chunks34(d)
 assert(c&&d[24]===8&&!d[26]&&!d[27]&&!d[28]&&W*H<3.4e7)
 let w=W*c,v=zblock(z,(w+1)*H),colors=new Uint8Array(H*w),j=0
 for(let i=0;i<H;i++){
   let t=v[j++];assert(t<5)
   for(let k=0;k<w;k++){
    let o=i*w+k,a=k>=c?colors[o-c]:0,b=i?colors[o-w]:0,f=i&&k>=c?colors[o-w-c]:0,p=v[j++]
    if(t===1)p+=a;if(t===2)p+=b;if(t===3)p+=(a+b)>>>1
    if(t===4){let r=a+b-f,x=Math.abs(r-a),y=Math.abs(r-b),z=Math.abs(r-f);p+=x<=y&&x<=z?a:y<=z?b:f}
    colors[o]=p
   }
 }
 const pixel=(x,y)=>Array.from(colors.subarray((y*W+x)*c,(y*W+x+1)*c))
 const sample=(u,v)=>{let a=W*u-.5,b=(1-v)*H-.5,i=Math.floor(a),j=Math.floor(b),p=a-i,q=b-j
   function wrap(x,y){return pixel((x+W)%W,(y+H)%H)}
   let low=add(mul(wrap(i,j),1-p),mul(wrap(i+1,j),p)),high=add(mul(wrap(i,j+1),1-p),mul(wrap(i+1,j+1),p));return add(mul(low,1-q),mul(high,q))
 }
 return {W,H,c,colors,pixel,sample}
}


function commonPlanes39(m,eps=.00002,start=0){
 let fs=planes(m),r={same_count:0,same_m2:0,opposite_count:0,opposite_m2:0,added_same:0,added_opposite:0,examples:[]}
 for(let [i,f] of fs.entries()){
  let [a,b,c]=f.xyz,u=f.n.map(Math.abs),k=u.indexOf(Math.max(...u)),p=t=>t.map(v=>[v[(k+1)%3],v[(k+2)%3]]),set=p(f.xyz)
  for(let j=0;j<i;j++){
    let g=fs[j],h=dot(g.n,f.n)
    if(Math.abs(h)<.99999995||!g.xyz.every(x=>Math.abs(dot(x,f.n)-f.w)<eps)||!f.xyz.every(x=>Math.abs(dot(x,g.n)-g.w)<eps))continue
    let area=overlap34(set,p(g.xyz))/u[k]
    if(area<=.0000001)continue
    let tag=h>0?'same':'opposite'
    r[tag+'_count']++;r[tag+'_m2']+=area
    if(i>=start){r['added_'+tag]++;if(r.examples.length<8)r.examples.push([j,i,tag,area])}
  }
 }
 return r
}
function newTopology39(m,first){
 let fs=planes(m).slice(first),d=new Map,parts=[],vis=new Set,queue=[]
 for(let f of fs)for(let i=0;i<3;i++){
   let a=f.v[i],b=f.v[(i+1)%3],k=a<b?a+'/'+b:b+'/'+a
   if(!d.has(k))d.set(k,[])
   d.get(k).push([f,a<b?1:-1])
 }
 let tally=[0,0,0,0]
 let neighbors=new Map()
 for(let [k,v]of d){
   tally[0]++
   if(v.length===1)tally[1]++;else if(v.length>2)tally[2]++;else if(v[0][1]===v[1][1])tally[3]++
   for(let [f]of v){
     if(!neighbors.has(f.f))neighbors.set(f.f,[])
     neighbors.get(f.f).push(...v.map(([q])=>q))
   }
 }
 for(let g of fs){
   if(vis.has(g.f))continue
   queue=[g];let group=[]
   while(queue.length){
     let q=queue.pop();if(vis.has(q.f))continue;vis.add(q.f)
     group.push(q);queue.push(...neighbors.get(q.f))
   }
   let [a,b]=limits(group.flatMap(f=>f.xyz.flat())),v=0
   for(let f of group){let t=f.xyz.map(p=>sub(p,a));v+=dot(t[0],cross(t[1],t[2]))/6}
   parts.push({first:g.f,triangles:group.length,box:[a,b],relative_signed_sum_m3:+v.toFixed(6)})
 }
 return {edges:tally,components:parts}
}
function space38(m,W,margin=0){
 let used=new Uint8Array(W*W),arr=planes(m)
 for(let f of arr){
   let [a,b,c]=f.uv.map(p=>p.map(z=>z*W)),d=Math.sign(ar([a,b,c]))
   let points=[a,b,c],l=points.map((p,i)=>{
      let r=points[(i+1)%3],x=(p[1]-r[1])*d,y=(r[0]-p[0])*d
      return [x,y,x*p[0]+y*p[1]-(Math.abs(x)+Math.abs(y))*(.509+margin)]
   })
   let left=Math.max(0,Math.floor(Math.min(a[0],b[0],c[0])-1-margin)),right=Math.min(W-1,Math.ceil(Math.max(a[0],b[0],c[0])+margin)),
     down=Math.max(0,Math.floor(Math.min(a[1],b[1],c[1])-1-margin)),up=Math.min(W-1,Math.ceil(Math.max(a[1],b[1],c[1])+margin))
   for(let j=down;j<=up;j++){
     let lo=left,hi=right
     for(let k=0;k<3;k++){
        let [x,y,t]=l[k],q=t-y*(j+.5)
        if(x>0)lo=Math.max(lo,Math.ceil(q/x-.5))
        else if(x<0)hi=Math.min(hi,Math.floor(q/x-.5))
        else if(q>0)hi=-1
     }
     if(lo<=hi)used.fill(1,j*W+lo,j*W+hi+1)
   }
 }
 return {used}
}


function sample52(tex,u,v,c=3){
 const {W,H,colors,c:C}=tex
 if(c>=C)return c===3?255:0
 let a=u*W-.5,b=(1-v)*H-.5,i=Math.floor(a),j=Math.floor(b),x=a-i,y=b-j
 let x0=(i+W)%W,x1=(i+1+W)%W,y0=(j+H)%H*W,y1=(j+H+1)%H*W
 return (1-y)*((1-x)*colors[(x0+y0)*C+c]+x*colors[(x1+y0)*C+c])+y*((1-x)*colors[(x0+y1)*C+c]+x*colors[(x1+y1)*C+c])
}

function collisions53(m,first,eps=.00002){
 let all=planes(m),boxes=all.map(q=>limits(q.xyz.flat())),pairs=[]
 let IDs=boxes.map((v,i)=>i).sort((a,b)=>boxes[a][0][0]-boxes[b][0][0])
 for(let i=first;i<all.length;i++){
    let [a,b]=boxes[i],p=all[i],r=p.n.map(Math.abs),k=r.indexOf(Math.max(...r))
    let project=x=>x.xyz.map(v=>[v[(k+1)%3],v[(k+2)%3]])
    for(let j of IDs){
       let [c,d]=boxes[j]
       if(c[0]>b[0]+eps)break
       if(i<=j||d[0]<a[0]-eps||c[1]>b[1]+eps||c[2]>b[2]+eps||d[1]<a[1]-eps||d[2]<a[2]-eps)continue
       let q=all[j],h=dot(p.n,q.n)
       if(Math.abs(h)<.99999995||!p.xyz.every(x=>Math.abs(dot(x,q.n)-q.w)<eps)||!q.xyz.every(x=>Math.abs(dot(x,p.n)-p.w)<eps))continue
       let area=overlap34(project(p),project(q))/r[k]
       if(area>1e-7)pairs.push({i,j,area,dot:h})
    }
 }
 return pairs
}
function screen52(m,camera,opt={}){
 let {W,H,origin,x,y,view,w,h}=camera,off=opt.off||[.421,.637],count=W*H,depth=opt.depth||new Float64Array(count).fill(-Infinity),ids=opt.ids||new Int32Array(count).fill(-1)
 let U=opt.uv&&new Float32Array(count),V=opt.uv&&new Float32Array(count),dir=opt.front?1:-1
 for(let f of planes(m)){
    if(opt.keep&&!opt.keep(f)||dir>0&&(f.n[0]*view[0]+f.n[1]*view[1]+f.n[2]*view[2])<=1.e-9)continue
    let p=f.xyz[0],q=f.xyz[1],r=f.xyz[2]
    let loc0=p[0]-origin[0],loc1=p[1]-origin[1],loc2=p[2]-origin[2]
    let e10=q[0]-p[0],e11=q[1]-p[1],e12=q[2]-p[2],e20=r[0]-p[0],e21=r[1]-p[1],e22=r[2]-p[2]
    let ox=((loc0*x[0]+loc1*x[1]+loc2*x[2])/w+.5)*W-off[0],oy=((loc0*y[0]+loc1*y[1]+loc2*y[2])/h+.5)*H-off[1],ax=(e10*x[0]+e11*x[1]+e12*x[2])*W/w,ay=(e10*y[0]+e11*y[1]+e12*y[2])*H/h,bx=(e20*x[0]+e21*x[1]+e22*x[2])*W/w,by=(e20*y[0]+e21*y[1]+e22*y[2])*H/h,det=ax*by-ay*bx
    if(Math.abs(det)<1.e-10)continue
    let z0=(loc0*view[0]+loc1*view[1]+loc2*view[2]),az=(e10*view[0]+e11*view[1]+e12*view[2]),bz=(e20*view[0]+e21*view[1]+e22*view[2])
    let i0=Math.max(0,Math.ceil(ox+Math.min(0,ax,bx)-1.e-7)),i1=Math.min(W-1,Math.floor(ox+Math.max(0,ax,bx)+1.e-7)),j0=Math.max(0,Math.ceil(oy+Math.min(0,ay,by)-1.e-7)),j1=Math.min(H-1,Math.floor(oy+Math.max(0,ay,by)+1.e-7))
    let id=f.f,u0=f.uv[0][0],v0=f.uv[0][1],du=f.uv[1][0]-u0,dv=f.uv[1][1]-v0,eu=f.uv[2][0]-u0,ev=f.uv[2][1]-v0
    for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){
      let u=((i-ox)*by-(j-oy)*bx)/det,v=(ax*(j-oy)-ay*(i-ox))/det
      if(u< -1.e-8||v< -1.e-8||u+v>1.00000001)continue
      let z=z0+u*az+v*bz,k=i+W*j
      if(z<=depth[k])continue
      if(opt.cut&&opt.cut(u0+u*du+v*eu,v0+u*dv+v*ev))continue
      depth[k]=z;ids[k]=id
      if(U){U[k]=u0+u*du+v*eu;V[k]=v0+u*dv+v*ev}
    }
 }
 return {depth,ids,U,V,W,H}
}

function lit52(m,w,shot,tex,nmap,options={}){
 let ratio=options.scale??2,W=shot.W,H=shot.H,cam=camera34({...shot,W:W*ratio,H:H*ratio}),count=cam.W*cam.H
 let cut=(u,v)=>sample52(tex,u,v)<127.5
 let body=screen52(m,cam,{front:true,uv:true,cut}),windows=w&&!shot.bare?screen52(w,cam,{front:true}):null
 let panes=options.diffuser?screen52(options.diffuser,cam,{front:true}):null
 let list=planes(m),sky=unit(options.sun||[.31,-.53,.77]),views=[],pixels=new Uint8Array(3*W*H),z=body.depth
 for(let j=0;j<H;j++)for(let i=0;i<W;i++){
    let rgb=[0,0,0]
    for(let k=0;k<ratio;k++)for(let l=0;l<ratio;l++){
       let ix=i*ratio+l,iy=j*ratio+k,g=ix+cam.W*iy,id=body.ids[g],a=body.U[g],b=body.V[g]
       if(panes&&panes.depth[g]>body.depth[g]+.0004&&(!windows||panes.depth[g]>windows.depth[g])){
         // Cool grey translucent proxy with a faint view of the opaque surface behind it.
         for(let c=0;c<3;c++)rgb[c]+=.62*[172,218,231][c]+.38*(id<0?[231,236,239][c]:sample52(tex,a,b,c))
         continue
       }
       if(windows&&windows.depth[g]>body.depth[g]+.0007){rgb[0]+=50;rgb[1]+=91;rgb[2]+=114;continue}
       if(id<0){rgb[0]+=231;rgb[1]+=236;rgb[2]+=239;continue}
       let t=list[id],n=t.n
       let intensity=.52+.54*Math.max(0,dot(n,sky))+.096*Math.max(0,n[2])+.06*Math.max(0,dot(cam.view,n))
       let d0=7*shot.w/cam.W
       if(ix>0&&z[g-1]-z[g]>d0)intensity*=.93
       if(iy+1<cam.H&&z[g+cam.W]-z[g]>d0)intensity*=.93
       for(let c=0;c<3;c++)rgb[c]+=sample52(tex,a,b,c)*intensity
    }
    let k=3*(i+W*(H-1-j));for(let c=0;c<3;c++)pixels[k+c]=Math.min(255,Math.max(0,Math.round(rgb[c]/ratio**2)))
 }
 return {pixels,W,H}
}

function verifyViews55(info,get,texture,sheet){
 let views=info.view_files.map(sheet),count=0,max=0,bad=0,total=0
 for(let l of [0,1,2])for(let trial of [0,1]){
    let m=get(l,'',trial),win=get(l,'_Win',trial),base=texture('BaseColor',trial,l!==2)
    for(let [i,list]of info.combinations.entries())for(let [j,[layer,changed]]of list.entries()){
       if(l!==layer||trial!==changed)continue
       let pic=views[i]
       for(let [y,cam]of info.cameras[i].entries()){
          let image=lit52(m,win,cam,base,null,{scale:2,sun:[-.54,-.52,.71],diffuser:l<2?get(l,'_Gls',trial):null})
          assert(pic.c===3&&pic.W===3*(image.W+6)-6&&pic.H===3*(image.H+6)-6)
          for(let r=0;r<image.H;r++){
             let o=3*((y*(image.H+6)+r)*pic.W+j*(image.W+6)),p=3*image.W*r
             for(let t=0;t<3*image.W;t++){
                let v=Math.abs(image.pixels[p+t]-pic.colors[o+t]);total++;if(v){bad++;max=Math.max(max,v)}
             }
          }
          count++
       }
    }
 }
 assert(count===info.view_files.length*9&&bad<=total*.00001,'view drift')
 return {count,total,bad,max}
}


function iq72(flat,u=1){
 let totals={faces:flat.length,zeros:0,small:0,inv:0,intersections:0,max_area:0},bad=new Set,pairs=[]
 let list=[]
 for(let i=0;i<flat.length;i++){
   let f=flat[i],q=f.q||f.uv,area=ar(q)
   if(Math.abs(area)<=2.0e-9*u*u){bad.add(i);totals.small++}
   if(area===0)totals.zeros++
   if(area*f.sign<0){totals.inv++;bad.add(i)}
   let [a,b]=limits(q.flat(),2);list.push({i,q,a,b,l:f.l})
 }
 list.sort((a,b)=>a.a[0]-b.a[0])
 for(let i=0;i<list.length;i++){
   let a=list[i]
   for(let j=i+1;j<list.length&&list[j].a[0]<a.b[0];j++){
       let b=list[j];if(a.l!==b.l||b.a[1]>=a.b[1]||a.a[1]>=b.b[1])continue
       if(!ar(a.q)||!ar(b.q))continue
       let v=overlap34(a.q,b.q)/(u*u)
       if(v>1.e-9){totals.intersections++;totals.max_area=Math.max(totals.max_area,v);bad.add(a.i);bad.add(b.i);pairs.push([a.i,b.i])}
   }
 }
 return {totals,bad,pairs}
}
function aq72(m){
 let faces=planes(m).map(g=>({sign:Math.sign(ar(g.uv)),l:0,uv:g.uv.map(p=>p.map(Math.fround))}))
 return {raw:iq72(faces).totals,half:iq72(faces.map(g=>({...g,q:g.uv.map(v=>v.map(Math.f16round))}))).totals}
}
function contact11(m,eps=.00002,start=0){
 let fs=planes(m),r={same_count:0,same_m2:0,opposite_count:0,opposite_m2:0,added_same:0,added_opposite:0,examples:[]}
 let L=fs.map(f=>({f,b:limits(f.xyz.flat())})).sort((a,b)=>a.b[0][0]-b.b[0][0])
 for(let i=0;i<L.length;i++){
   let {f,b}=L[i],A=f.f,u=f.n.map(Math.abs),k=u.indexOf(Math.max(...u)),p=t=>t.map(v=>[v[(k+1)%3],v[(k+2)%3]]),set=null
   for(let j=i+1;j<L.length;j++){
      let {f:g,b:c}=L[j]
      if(c[0][0]>b[1][0]+eps)break
      if(c[0][1]>b[1][1]+eps||b[0][1]>c[1][1]+eps||c[0][2]>b[1][2]+eps||b[0][2]>c[1][2]+eps)continue
      let h=dot(g.n,f.n)
      if(Math.abs(h)<.99999995||!g.xyz.every(x=>Math.abs(dot(x,f.n)-f.w)<eps)||!f.xyz.every(x=>Math.abs(dot(x,g.n)-g.w)<eps))continue
      let first=A>g.f?p(g.xyz):(set??=p(f.xyz)),second=A>g.f?(set??=p(f.xyz)):p(g.xyz)
      let area=overlap34(first,second)/u[k]
      if(area<=.0000001)continue
      let tag=h>0?'same':'opposite'
      r[tag+'_count']++;r[tag+'_m2']+=area
      if(A>=start||g.f>=start){r['added_'+tag]++;r.examples.push([Math.min(A,g.f),Math.max(A,g.f),tag,area])}
   }
 }
 return r
}
// Preserve the perimeter, every corner pair and the mapping on planar, affine charts.
function chart8(group,strip=false){
 let nodes=[],ids=new Map(),edges=new Map()
 for(let f of group){
    const face=f.xyz.map((p,j)=>{
      let v=f.v?.[j],uv=f.uv[j],k=p.join(',')+'/'+uv.join(',')
      if(!ids.has(k)){ids.set(k,nodes.length);nodes.push({v,p,uv})}
      return ids.get(k)
    })
    for(let j=0;j<3;j++){
      let a=face[j],b=face[(j+1)%3]
      if(!edges.delete(b+'/'+a)){assert(!edges.has(a+'/'+b));edges.set(a+'/'+b,[a,b])}
    }
 }
 let e=new Map(edges.values()),P=[]
 if(e.size!==edges.size||nodes.length!==e.size||e.size<3)return null
 let v=edges.values().next().value[0],initial=v
 while(e.has(v)){P.push(nodes[v]);let t=e.get(v);e.delete(v);v=t}
 if(e.size||v!==initial)return null
 return P
}
function tri8(P,normal,sign,section='tri',force=null){
 const N=P.length,d=normal.map(Math.abs),k=d.indexOf(Math.max(...d))
 const spaces=[P.map(o=>[o.p[(k+1)%3],o.p[(k+2)%3]]),P.map(o=>o.uv.map(Math.fround)),P.map(o=>o.uv.map(Math.f16round))]
 const signs=[Math.sign(normal[k]),sign,sign]
 const score=(a,b,c)=>{
   let q=1
   for(let i=0;i<3;i++){
     let s=spaces[i],x=s[a],y=s[b],z=s[c],A=ar([x,y,z])*signs[i]
     if(A<=(i===0?2e-10:2.01e-9))return -1
     let E=0;for(let j of [0,1])E+=(x[j]-y[j])**2+(x[j]-z[j])**2+(y[j]-z[j])**2
     q=Math.min(q,A/E)
   }
   return q
 }
 let R=Array.from({length:N},()=>new Float64Array(N)),E=Array.from({length:N},()=>new Int32Array(N))
 for(let i=0;i<N-1;i++)R[i][i+1]=1
 for(let step=2;step<N;step++)for(let a=0;a+step<N;a++){
   let c=a+step,best=0
   for(let b=a+1;b<c;b++){
     let val=Math.min(R[a][b],R[b][c]);if(val<=best)continue
     let q=Math.min(val,score(a,b,c))
     if(q>best){E[a][c]=b;best=q}
   }
   R[a][c]=best
 }
 if(!R[0][N-1])return null
 let out=[],topology=[]
 function add(a,b,c){
   let r=[P[a],P[b],P[c]]
   assert(score(a,b,c)>0,'retile triangle')
   out.push({xyz:r.map(x=>x.p),uv:r.map(x=>x.uv),section});topology.push([a,b,c])
 }
 function fill(a,c){
   if(a+1===c)return
   let b=E[a][c];add(a,b,c);fill(a,b);fill(b,c)
 }
 if(force){for(let f of force)add(...f)}else fill(0,N-1)
 return {out,topology,score:R[0][N-1]}
}
function surfaces15(out){
 return {faces:out.map((r,f)=>{
  let [a,b,c]=r.xyz,h=cross(sub(b,a),sub(c,a)),n=unit(h),area=Math.hypot(...h)*.5
  return {...r,f,n,area,w:dot(n,a)}
 })}
}

function paneCheck9(m,w,bands=8,old=false){
 let body=scene32(m),total=0,area=0,gap=[],fails=0,worst=[],misses=[],proud=0,buried=0,far=0,wall=0,near=0,points=0,fp=0
 for(let f of planes(w)){
   let v=0,m=0,c=0
   for(let i=0;i<bands;i++)for(let j=0;i+j<bands;j++){
     let r=(i+.291)/bands,s=(j+.373)/bands,p=rayBlend32(f.xyz,r,s),d=mul(f.n,-1),h=body.intersect(plus(p,f.n,.00001),d,.4,(g)=>dot(g.n,f.n)>.82)
     total++;c++
     if(h.i<0){m++;if(misses.length<6)misses.push([f.f,nd(p,6)]);continue}
     let delta=h.d-.00001
     gap.push(delta)
     if(delta<.001){near++;if(worst.length<6)worst.push([f.f,h.i,delta])}
     if(delta>.05)far++
     if(delta>.20)v++
     if(!old&&delta>.05)fp++
     let front=body.intersect(plus(p,f.n,.0004),f.n,.40,(g)=>dot(g.n,f.n)>.35)
     if(front.i>=0){proud++;if(front.d<.001)buried++}
   }
   fails+=m;wall+=f.area*m/c;points+=v;area+=f.area
 }
 return {triangles:planes(w).length,area,total,fails,wall,misses,worst,near,far,points,proud,buried,gap:quant(gap,[0,.05,.5,.95,1],8)}
}

function segments52(body,win,tolerance=.0001){
 let M=planes(body),W=planes(win),keys=new Map()
 let each=(f,cb)=>{
   let [a,b]=limits(f.xyz.flat()),lo=a.map(x=>Math.floor((x-.001)*.5)),hi=b.map(x=>Math.floor((x+.001)*.5))
   for(let x=lo[0];x<=hi[0];x++)for(let y=lo[1];y<=hi[1];y++)for(let z=lo[2];z<=hi[2];z++)cb((x*2048+y)*2048+z)
 }
 for(let f of M)each(f,k=>{if(!keys.has(k))keys.set(k,[]);keys.get(k).push(f.f)})
 let reports=[]
 for(let g of W){
   let [a,b]=limits(g.xyz.flat()),h=g.w,n=g.n
   let walls=new Set()
   each(g,k=>{for(let i of keys.get(k)||[])walls.add(i)})
   let cuts=g.xyz.map((p,j)=>{let v=unit(cross(n,sub(g.xyz[(j+1)%3],p)));return [v,dot(v,p)]})
   for(let i of walls){
     let f=M[i],Q=f.xyz
     if(!f||Math.abs(dot(f.n,n))>.99999999)continue
     if(a.some((l,j)=>Q.every(p=>p[j]<l-tolerance)||Q.every(p=>p[j]>b[j]+tolerance)))continue
     let zd=Q.map(p=>dot(n,p)-h)
     if(Math.max(...zd)<=tolerance||Math.min(...zd)>=-tolerance)continue
     let xd=g.xyz.map(p=>dot(f.n,p)-f.w)
     if(Math.max(...xd)<=tolerance||Math.min(...xd)>=-tolerance)continue
     let P=[]
     for(let j=0;j<3;j++){
        let k=(j+1)%3,z=zd[j]
        if(z===0)P.push(Q[j])
        if(z*zd[k]<0)P.push(plus(Q[j],sub(Q[k],Q[j]),z/(z-zd[k])))
     }
     if(P.length!==2)continue
     let [p,q]=P,ok=true
     for(let [u,d]of cuts){
        let x=dot(p,u)-d,y=dot(q,u)-d
        if(x<tolerance&&y<tolerance){ok=false;break}
        if(x*y<0){
            let t=plus(p,sub(q,p),x/(x-y))
            if(x<0)p=t;else q=t
        }
     }
     if(ok&&Math.hypot(...sub(p,q))>tolerance){
       let type=Math.abs(f.n[2])<.001?'side':Math.abs(f.n[2])>.99999?'flat':'slope'
       reports.push({body:f.f,win:g.f,p,q,type,length:Math.hypot(...sub(p,q))})
     }
   }
 }
 return reports
}
function cross37(m,w){
 let mx=planes(m).length
 let F=[...planes(m),...planes(w).map(f=>({...f,f:f.f+mx}))].map(f=>{
    let vn=f.n,q=[-vn[1],vn[0]],t=f.xyz.map(x=>x[0]*q[0]+x[1]*q[1])
    return {f,a:Math.min(...t),b:Math.max(...t),q,t,box:limits(f.xyz.flat())}
 }).sort((a,b)=>a.box[0][0]-b.box[0][0])
 let signs=[],eps=.0001
 for(let i=0;i<F.length;i++){
    let A=F[i],s=A.f.n,bb=A.box
    for(let j=i+1;j<F.length;j++){
       let B=F[j],r=B.f.n,c=B.box
       if(c[0][0]>=bb[1][0]+eps)break
       if((A.f.f>=mx)===(B.f.f>=mx))continue
       if(c[0][1]>bb[1][1]+eps||c[1][1]<bb[0][1]-eps||c[0][2]>bb[1][2]-eps||c[1][2]<bb[0][2]+eps)continue
       if(Math.abs(s[2])+Math.abs(r[2])>.001)continue
       let det=s[0]*r[1]-s[1]*r[0]
       if(Math.abs(det)<.001)continue
       let x=(A.f.w*r[1]-B.f.w*s[1])/det,y=(B.f.w*s[0]-A.f.w*r[0])/det
       function zext(C){
          let t=x*C.q[0]+y*C.q[1]
          if(t<=C.a+eps||t>=C.b-eps)return null
          let Z=[]
          for(let a=0;a<3;a++){
             let b=(a+1)%3,h=C.t[a]-t,k=C.t[b]-t
             if(h*k<=0&&h!==k)Z.push(C.f.xyz[a][2]+(C.f.xyz[b][2]-C.f.xyz[a][2])*h/(h-k))
          }
          return [Math.min(...Z),Math.max(...Z)]
       }
       let z=zext(A),w=zext(B)
       if(z&&w&&Math.max(w[0],z[0])<Math.min(w[1],z[1])-eps)
        signs.push([A.f.f,B.f.f,x,y,Math.max(w[0],z[0]),Math.min(w[1],z[1])])
    }
 }
 return signs.map(([a,b,...s])=>a>=mx?[b,a-mx,...s]:[a,b-mx,...s])
}
function paneMeets14(m){
 let F=planes(m).map(f=>{
    let vn=f.n,q=[-vn[1],vn[0]],t=f.xyz.map(x=>x[0]*q[0]+x[1]*q[1])
    return {f,a:Math.min(...t),b:Math.max(...t),q,t,box:limits(f.xyz.flat())}
 }).sort((a,b)=>a.box[0][0]-b.box[0][0])
 let signs=[],eps=.0001
 for(let i=0;i<F.length;i++){
    let A=F[i],s=A.f.n,bb=A.box
    for(let j=i+1;j<F.length;j++){
       let B=F[j],r=B.f.n,c=B.box
       if(c[0][0]>=bb[1][0]+eps)break
       if(c[0][1]>bb[1][1]+eps||c[1][1]<bb[0][1]-eps||c[0][2]>bb[1][2]-eps||c[1][2]<bb[0][2]+eps)continue
       if(Math.abs(s[2])+Math.abs(r[2])>.001)continue
       let det=s[0]*r[1]-s[1]*r[0]
       if(Math.abs(det)<.001)continue
       let x=(A.f.w*r[1]-B.f.w*s[1])/det,y=(B.f.w*s[0]-A.f.w*r[0])/det
       function zext(C){
          let t=x*C.q[0]+y*C.q[1]
          if(t<=C.a+eps||t>=C.b-eps)return null
          let Z=[]
          for(let a=0;a<3;a++){
             let b=(a+1)%3,h=C.t[a]-t,k=C.t[b]-t
             if(h*k<=0&&h!==k)Z.push(C.f.xyz[a][2]+(C.f.xyz[b][2]-C.f.xyz[a][2])*h/(h-k))
          }
          return [Math.min(...Z),Math.max(...Z)]
       }
       let z=zext(A),w=zext(B)
       if(z&&w&&Math.max(w[0],z[0])<Math.min(w[1],z[1])-eps)
        signs.push([A.f.f,B.f.f,x,y,Math.max(w[0],z[0]),Math.min(w[1],z[1])])
    }
 }
 return signs
}
function profile(m,g,z){
 let {step,W,H,origin,off}=g
 let P=[W,H].map(n=>[new Float64Array(n).fill(Infinity),new Float64Array(n).fill(-Infinity)])
 let length=0,edges=0
 for(let f of planes(m)){
   let s=[],paint=m.mask?.marked.has(f.f)
   for(let j=0;j<3;j++){
     let p=f.xyz[j],q=f.xyz[(j+1)%3]
     if((p[2]<z)===(q[2]<z))continue
     let t=(z-p[2])/(q[2]-p[2]),D=plus(p,sub(q,p),t)
     if(paint){let u=f.uv[j],v=f.uv[(j+1)%3];D.push(...plus(u,sub(v,u),t))}
     s.push(D)
   }
   if(s.length!==2)continue
   edges++;length+=Math.hypot(s[0][0]-s[1][0],s[0][1]-s[1][1])
   for(let i=0;i<2;i++){
     let n=i?H:W,x0=origin[i]+(off[i]-n/2)*step,a=s[0],b=s[1]
     if(a[i]>b[i]){a=s[1];b=s[0]}
     if(b[i]-a[i]<1e-10)continue
     let left=Math.max(0,Math.ceil((a[i]-x0)/step)),right=Math.min(n-1,Math.floor((b[i]-x0)/step))
     for(let k=left;k<=right;k++){
        let t=(x0+k*step-a[i])/(b[i]-a[i]),y=a[1-i]+(b[1-i]-a[1-i])*t
        if(paint&&m.mask.masked(a[3]+(b[3]-a[3])*t,a[4]+(b[4]-a[4])*t))continue
        if(y<P[i][0][k])P[i][0][k]=y
        if(y>P[i][1][k])P[i][1][k]=y
     }
   }
 }
 return {P,edges,length:+length.toFixed(4)}
}
function contourStats(ms,grid,pairs=[[0,1],[1,2]],levels=[.0157,.0751,.2503,1.2001]){
 return levels.map(z=>{
    let data=ms.map(m=>profile(m,grid,z))
    let stats=pairs.map(([i,j])=>{
      let p=data[i].P,q=data[j].P,matched=0,absent=0,extra=0,diff=[],gt02=0,gt05=0,peak=-1,at=null,sum=0
      for(let axis of [0,1])for(let side of [0,1])for(let [k,a]of p[axis][side].entries()){
        let b=q[axis][side][k]
        if(!isFinite(a)&&!isFinite(b))continue
        if(!isFinite(a)){extra++;continue}
        if(!isFinite(b)){absent++;continue}
        matched++
        let d=Math.abs(a-b)
        diff.push(d);sum+=d
        if(d>.02)gt02++
        if(d>.05)gt05++
        if(d>peak){
          let n=p[axis][side].length
          peak=d;at={axis,side,along:+(grid.origin[axis]+grid.step*(k+grid.off[axis]-n/2)).toFixed(5),extreme:nd([a,b],5)}
        }
      }
      return {pair:''+i+j,matched,absent,extra,gt02,gt05,mean:matched?+(sum/matched).toFixed(6):null,abs_m:quant(diff,[.5,.95,.99,1],6),at}
    })
    return {z,edges:data.map(v=>v.edges),length:data.map(v=>v.length),stats}
 })
}
function gridSpec(ms,off=[.321752,.64196]){
 let [p,q]=limits(ms.flatMap(m=>limits(m.p).flat()))
 let w=q[0]-p[0],h=q[1]-p[1],step=Math.max(.036,Math.ceil(1000*Math.max(Math.sqrt(w*h/520000),Math.max(w,h)/1340))/1000)
 let W=Math.ceil(w/step)+4,H=Math.ceil(h/step)+4,origin=[(q[0]+p[0])/2,(q[1]+p[1])/2,0]
 return {W,H,origin,w:W*step,h:H*step,step,off}
}
function topAndBottom(m,grid){
 let {W,H,w,h,origin,step,off}=grid
 let u=new Float64Array(W*H).fill(-Infinity),d=new Float64Array(W*H).fill(Infinity)
 let uf=new Int32Array(W*H).fill(-1),df=new Int32Array(W*H).fill(-1)
 let x0=origin[0]+step*(off[0]-W/2),y0=origin[1]+step*(off[1]-H/2)
 for(let f of planes(m)){
    let paint=m.mask?.marked.has(f.f)
    let [a,b,c]=f.xyz,X=(a[0]-x0)/step,Y=(a[1]-y0)/step
    let x=(b[0]-a[0])/step,y=(b[1]-a[1])/step,p=(c[0]-a[0])/step,q=(c[1]-a[1])/step
    let det=x*q-y*p,dx=b[2]-a[2],dy=c[2]-a[2]
    if(Math.abs(det)<1.e-10)continue
    let x1=Math.max(0,Math.ceil(X+Math.min(0,x,p)-1e-7)),x2=Math.min(W-1,Math.floor(X+Math.max(0,x,p)+1e-7))
    let y1=Math.max(0,Math.ceil(Y+Math.min(0,y,q)-1e-7)),y2=Math.min(H-1,Math.floor(Y+Math.max(0,y,q)+1e-7))
    for(let j=y1;j<=y2;j++)for(let i=x1;i<=x2;i++){
       let A=((i-X)*q-(j-Y)*p)/det,B=(x*(j-Y)-y*(i-X))/det
       if(A< -1.e-8||B< -1.e-8||A+B>1.00000001)continue
       if(paint){
         let [L,T,R]=f.uv
         if(m.mask.masked(L[0]+A*(T[0]-L[0])+B*(R[0]-L[0]),L[1]+A*(T[1]-L[1])+B*(R[1]-L[1])))continue
       }
       let z=a[2]+A*dx+B*dy,k=i+W*j
       if(z>u[k]){u[k]=z;uf[k]=f.f}
       if(z<d[k]){d[k]=z;df[k]=f.f}
    }
 }
 return {u,d,df,uf}
}
function summarizePatches(mask,kinds,g,A,B,L,R){
 let {W,H,origin,off,step}=g,results=[],seen={},queue=new Int32Array(mask.length)
 let pos=(x,y)=>[origin[0]+(x+off[0]-W/2)*step,origin[1]+(y+off[1]-H/2)*step]
 for(let p=0;p<mask.length;p++){
    let mark=mask[p];if(!mark)continue
    let first=0,last=1,left=W,right=-1,low=H,top=-1,gap=-1,at=p
    queue[0]=p;mask[p]=0
    while(first<last){
       let k=queue[first++],x=k%W,y=(k/W)|0
       if(x<left)left=x;if(x>right)right=x;if(y<low)low=y;if(y>top)top=y
       let delta=isFinite(A[k])&&isFinite(B[k])?Math.abs(A[k]-B[k]):0
       if(delta>gap+1e-9){gap=delta;at=k}
       if(x>0&&mask[k-1]===mark){queue[last++]=k-1;mask[k-1]=0}
       if(x+1<W&&mask[k+1]===mark){queue[last++]=k+1;mask[k+1]=0}
       if(y>0&&mask[k-W]===mark){queue[last++]=k-W;mask[k-W]=0}
       if(y+1<H&&mask[k+W]===mark){queue[last++]=k+W;mask[k+W]=0}
    }
    let key=kinds[mark],group=seen[key]??={parts:0,big:[]}
    group.parts++
    if(group.big.length===3&&group.big[2].cells>=last)continue
    let w={cells:last,m2:+(last*step*step).toFixed(5),extent:[nd(pos(left,low),4),nd(pos(right,top),4)],probe:nd(pos(at%W,Math.floor(at/W)),7),z:[A[at],B[at]].map(q=>isFinite(q)?+q.toFixed(6):null),faces:[L[at],R[at]]}
    group.big.push(w);group.big.sort((a,b)=>b.cells-a.cells);group.big.length=Math.min(group.big.length,3)
 }
 return seen
}
function gridSurvey(ms,grid,full=true){
 const types=['quiet','threshold','elevated','base','lostFoot','newFoot','lostAbove','newAbove']
 let sections=ms.map(m=>topAndBottom(m,grid)),rows=[]
 for(let [i,j]of [[0,1],[1,2]]){
   let a=sections[i],b=sections[j],N=grid.W*grid.H
   let codes=new Uint8Array(N),roof=new Uint8Array(N)
   let counts=Object.fromEntries(types.map(k=>[k,0]))
   let common=0,contactA=0,contactB=0,lowChanges=0,top_gt_1m=0,roof_gt_1m=0,roofRise=0,lowerPeak=0,topPeak=0
   for(let k=0;k<N;k++){
      let x=a.d[k],y=b.d[k],A=a.u[k],B=b.u[k],m=x<=.05,n=y<=.05
      if(m)contactA++
      if(n)contactB++
      if(!isFinite(A)&&!isFinite(B))continue
      if(!isFinite(A))codes[k]=n?5:7
      else if(!isFinite(B))codes[k]=m?4:6
      else{
         common++
         let d=Math.abs(x-y),t=Math.abs(A-B)
         lowerPeak=Math.max(lowerPeak,d);topPeak=Math.max(topPeak,t)
         if(m!==n)lowChanges++
         if(d>.05)codes[k]=m!==n?1:m?3:2
         if(t>1){
            top_gt_1m++
            if(Math.min(A,B)>2){roof_gt_1m++;if(B>A)roofRise++;roof[k]=B>A?2:1}
         }
      }
      counts[types[codes[k]]]++
   }
   assert(common===counts.quiet+counts.threshold+counts.elevated+counts.base)
   let cases=contactB-contactA-counts.newFoot+counts.lostFoot
   assert(Math.abs(cases)<=lowChanges&&(lowChanges+cases)%2===0)
   let cells={...counts,common,contactA,contactB,lowChanges,contactGain:(lowChanges+cases)/2,contactLoss:(lowChanges-cases)/2,lower_gt_5cm:counts.threshold+counts.elevated+counts.base,top_gt_1m,roof_gt_1m,roofRise}
   let m2=Object.fromEntries(Object.entries(cells).map(([k,v])=>[k,+(v*grid.step**2).toFixed(5)]))
   let q={pair:''+i+j,m2}
   if(full)Object.assign(q,{cells,lowerPeak:+lowerPeak.toFixed(6),topPeak:+topPeak.toFixed(6),ground:summarizePatches(codes,types,grid,a.d,b.d,a.df,b.df),roof:summarizePatches(roof,[null,'roofLoss','roofGain'],grid,a.u,b.u,a.uf,b.uf)})
   rows.push(q)
 }
 return rows
}


function recheck67(F,m){
 let V=planes(m),r={faces:V.length,errors:0,geometry:0,uv:0}
 assert(V.length===F.length,'number of triangles '+m.f+' '+V.length+' '+F.length)
 for(let [i,f]of V.entries())for(let j=0;j<3;j++){
    let a=Math.hypot(...sub(f.xyz[j],F[i].xyz[j])),b=Math.hypot(...sub(f.uv[j],F[i].uv[j]))
    r.geometry=Math.max(r.geometry,a);r.uv=Math.max(r.uv,b)
    if(a>1e-6||b>1e-7)r.errors++
 }
 assert(r.errors===0,'surface drift '+m.f)
 return r
}
function compactContact67(m){
 let {examples,...stats}=contact11(m)
 return {...stats,examples:examples.slice(0,4)}
}
function windows67(m,w,trial,t){
 let C=segments52(m,w),p=paneCheck9(m,w,9,!trial)
 return {t,trial,uv:aq72(w),coincident:compactContact67(w),glass_intersections:paneMeets14(w).length,opaque_vertical_pairs:cross37(m,w).length,
   any_orientation:C.length,pair_type:Object.fromEntries(['side','slope','flat'].map(k=>[k,C.filter(p=>p.type===k).length])),p}
}

function patchGroups12(m,target){
 let fs=planes(m),used=new Map,mp=new Map
 let key=f=>{
   let l=f.xyz.map((p,i)=>Math.hypot(...sub(p,f.xyz[(i+1)%3]))),j=l.indexOf(Math.max(...l))
   let x=f.xyz[j].join(','),y=f.xyz[(j+1)%3].join(',')
   return [j,x+'_'+y,y+'_'+x]
 }
 for(let f of fs) {
   let [i,k]=key(f)
   if(!mp.has(k))mp.set(k,[])
   mp.get(k).push([i,f])
 }
 const orient=f=>{let u=f.n.map(Math.abs),i=u.indexOf(Math.max(...u)),a=(i+1)%3,b=(i+2)%3;return {i,a,b,sg:Math.sign(f.n[i])}}
 for(let ix of target){
   if(used.has(ix))continue
   let f=fs[ix],{i,a,b,sg}=orient(f),[j,k,q]=key(f)
   let pair=null,ray=0
   function corner(g,l){return {p:g.xyz[l%3],uv:g.uv[l%3]}}
   for(let [r,g]of mp.get(q)||[]){
     if(used.has(g.f)||dot(g.n,f.n)<.999999999||Math.abs(dot(f.n,g.xyz[(r+2)%3])-f.w)>.00001)continue
     let A=corner(f,j),B=corner(f,j+1),C=corner(f,j+2),D=corner(g,r+2)
     if(Math.hypot(...sub(add(C.p,D.p),add(A.p,B.p)))>.00002||
      Math.hypot(...sub(A.uv,corner(g,r+1).uv))>1.e-6||Math.hypot(...sub(B.uv,corner(g,r).uv))>1.e-6||
      Math.hypot(...sub(add(C.uv,D.uv),add(A.uv,B.uv)))>.00001)continue
     pair={f,other:g,points:[A,D,B,C],a,b,i,sg,area:f.area+g.area,hit:new Set,sign:Math.sign(ar(f.uv)),ix}
     break
   }
   let o=pair||{f,points:[0,1,2].map(j=>corner(f,j)),a,b,i,sg,area:f.area,hit:new Set,sign:Math.sign(ar(f.uv)),ix}
   used.set(f.f,o)
   if(pair)used.set(pair.other.f,o)
 }
 return used
}
function reduce12(m,remove,prec=.000004){
 let C=contact11(m).examples.filter(([i,j,s])=>s==='same'&&!remove.has(i)&&!remove.has(j))
 let wanted=new Set(C.flatMap(q=>q.slice(0,2))),G=patchGroups12(m,wanted)
 let parts=[...new Set(G.values())]
 for(let [i,j] of C){
    let a=G.get(i),b=G.get(j)
    if(a===b)continue
    if(a.area>b.area||a.area===b.area&&a.ix<b.ix)b.hit.add(a);else a.hit.add(b)
 }
 let rep=new Map(),tally={pairs:C.length,polygons:parts.length,duos:parts.filter(a=>a.other).length,originals:0,after:0,removed_m2:0,rescue:0,rescueArea:0,maxU:0,tiny:0}
 for(let w of parts){
   if(!w.hit.size)continue
   let {a,b,i,sg,points}=w
   let area=P=>P.slice(2).reduce((v,p,j)=>v+Math.hypot(...cross(sub(P[j+1].p,P[0].p),sub(p.p,P[0].p)))/2,0)
   function cut(P,u,v){
      let x=u.p,y=v.p,da=y[a]-x[a],db=y[b]-x[b],s=sg/Math.hypot(da,db)
      const d=p=>((p[b]-x[b])*da-(p[a]-x[a])*db)*s
      let left=[],right=[],D=P.map(q=>d(q.p)).map(r=>Math.abs(r)<prec?0:r)
      if(D.every(x=>x>=0))return [P,[]]
      if(D.every(x=>x<=0))return [[],P]
      for(let j=0;j<P.length;j++){
        let r=(j+1)%P.length,A=P[j],B=P[r]
        if(D[j]<=0)right.push(A)
        if(D[j]>=0)left.push(A)
        if(D[j]*D[r]>=0)continue
        let t=D[j]/(D[j]-D[r])
        let q={p:plus(A.p,sub(B.p,A.p),t),uv:plus(A.uv,sub(B.uv,A.uv),t)}
        left.push(q);right.push(q)
      }
      return [left,right]
   }
   function minus(P,Q){
      let R=P,off=[]
      for(let j=0;j<Q.length;j++){
         let [inside,outside]=cut(R,Q[j],Q[(j+1)%Q.length])
         if(inside.length<3)return [P]
         R=inside
         if(outside.length>2)off.push(outside)
      }
      if(area(R)<1.e-11)return [P]
      return off
   }
   let work=[points]
   for(let q of w.hit)work=work.flatMap(P=>minus(P,q.points))
   let next=[]
   for(let P of work){
     let L=area(P)
     if(L<1.0e-9){tally.tiny+=L;continue}
     let T=tri8(P,w.f.n,w.sign,'trim')
     if(!T){T=adjust93(P,w.f.n,w.sign,'trim');if(T){tally.rescue++;tally.rescueArea+=L;tally.maxU=Math.max(tally.maxU,T.delta)}}
     if(!T){
        let base=P.reduce((s,q)=>add(s,q.uv),[0,0]).map(v=>v/P.length)
        let offset=[0,0]
        outer:for(let k of [1,2,3,4,6,8,15])for(let d of [0,-1,1,-2,2])for(let e of [0,-1,1,-2,2]){
          let f=[d/8192,e/8192],v=P.map(q=>({p:q.p,uv:add(plus(base,sub(q.uv,base),k),f)}))
          if(v.some(q=>q.uv.some(x=>x<0||x>1)))continue
          T=tri8(v,w.f.n,w.sign,'trim')
          if(T){tally.maxU=Math.max(tally.maxU,...v.map((q,j)=>Math.hypot(...sub(q.uv,P[j].uv))));break outer}
        }
        tally.rescue++;tally.rescueArea+=L
        if(!T&&L<=.0000001){tally.tiny+=L;continue}if(!T)throw Error('trim '+w.ix+' '+JSON.stringify([L,P]))
     }
     next.push(...T.out)
   }
   tally.originals+=w.other?2:1;tally.after+=next.length
   tally.removed_m2+=w.area-work.reduce((a,P)=>a+area(P),0)
   rep.set(w.f.f,next)
   if(w.other)rep.set(w.other.f,[])
 }
 return {rep,tally}
}
function adjust93(P,n,sign,tag='cut'){
 const N=P.length
 const variants=P.map(({uv,p})=>{
   let var1=u=>{
     let h=Math.f16round(u),t=Math.max(2**-24,2**(Math.floor(Math.log2(Math.max(1e-10,Math.abs(h))))-10))
     let a=Math.f16round(h-t*.6),b=Math.f16round(h+t*.6)
     let choices=[u,(a+h)/2-t*.035,(b+h)/2+t*.035]
     return choices.map(Math.fround).filter(v=>v>0&&v<1)
   }
   let pset=var1(uv[0]).flatMap(x=>var1(uv[1]).map(y=>({p,uv:[x,y],cost:(x-uv[0])**2+(y-uv[1])**2,h:[Math.f16round(x),Math.f16round(y)]})))
   return pset.sort((a,b)=>a.cost-b.cost)
 })
 let best=Infinity,result=null
 const good=(a,b,c)=>ar([a.uv,b.uv,c.uv])*sign>2.1e-9&&ar([a.h,b.h,c.h])*sign>2.1e-9
 for(let offset=0;offset<N;offset++){
   let A=variants.slice(offset).concat(variants.slice(0,offset))
   for(let v of A[0]){
      if(v.cost>=best)continue
      let prev=A[1].map(o=>({q:[v,o],cost:v.cost+o.cost}))
      for(let i=2;i<N;i++){
         let next=[]
         for(let q of A[i]){
            let win=null,price=best
            for(let p of prev)if(p.cost+q.cost<price&&good(v,p.q.at(-1),q)){price=p.cost+q.cost;win=p.q}
            if(win)next.push({q:[...win,q],cost:price})
         }
         prev=next
      }
      for(let {q,cost}of prev)if(cost<best){
         let m=tri8(q,n,sign,tag)
         if(m){result=m;best=cost}
      }
   }
 }
 return result&&{...result,delta:Math.sqrt(best)}
}
function scrub94(src){
 let out=src,passes=[]
 for(let tol of [.000004,.000000001]){
   let q=surfaces15(out),clip=reduce12(q,new Set,tol)
   if(!clip.tally.pairs)break
   let orig=out
   out=orig.flatMap((f,i)=>clip.rep.get(i)?.map(v=>({...v,origin_index:f.origin_index}))||[f])
   passes.push(clip.tally)
 }
 return {out,passes}
}
function float94(m){
 let bad=[],nr=0,uv=0,zero=0,thin=0,dp=1,amin=Infinity
 for(let f of planes(m)){
    let [a,b,c]=f.xyz.map(p=>p.map(Math.fround)),q=cross(sub(b,a),sub(c,a)),t=Math.hypot(...q)*.5
    let k=t?dot(f.n,unit(q)):-1,h=ar(f.uv.map(t=>t.map(Math.fround)))
    if(t<1e-10)zero++
    if(k<.999)nr++
    if(t<1.e-7)thin++
    if(Math.abs(h)<1e-12)uv++
    amin=Math.min(amin,t);dp=Math.min(dp,k)
    if((k<.999||t<1.e-8||Math.abs(h)<1e-12)&&bad.length<6)bad.push([f.f,t,k,nd(f.xyz.flat(),8)])
 }
 return {nr,uv,zero,thin,dp,amin,bad}
}
function orient98(a,b,c){
 return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
}
function hull98(P){
 let K=[...new Map(P.map(x=>[nd(x,5).join(','),x])).values()].sort((a,b)=>a[0]-b[0]||a[1]-b[1])
 function side(k){
   let q=[]
   for(let p of k){while(q.length>1&&orient98(q.at(-2),q.at(-1),p)<=1e-7)q.pop();q.push(p)}
   return q.slice(0,-1)
 }
 return side(K).concat(side(K.reverse()))
}
function region98(P,evalBound){
 let R=[]
 for(let i=0;i<P.length;i++){
   let p=P[i],q=P[(i+1)%P.length],a=evalBound(p),b=evalBound(q)
   if(Math.abs(a)<1e-6)a=0
   if(Math.abs(b)<1e-6)b=0
   if(a>=0)R.push(p)
   if(a*b<0)R.push(plus(p,sub(q,p),a/(a-b)))
 }
 return R
}
function planeTri98(P,Q,H){
 const count=P.length,K=Q.map(p=>p.map(Math.f16round))
 const cost=(i,j,k)=>{
    let u=orient98(P[i],P[j],P[k]),v=orient98(Q[i],Q[j],Q[k]),w=orient98(K[i],K[j],K[k])
    if(Math.min(u,v,w)<=1e-11)return 0
    return Math.min(u,1e-2)*Math.min(w/v,v/w,1)
 }
 let scores=Array.from({length:count},()=>[]),tri=[]
 for(let i=0;i<count-1;i++)scores[i][i+1]={q:1,at:-1}
 for(let span=2;span<count;span++)for(let i=0;i+span<count;i++){
    let j=i+span,Z=scores[i][j]={q:0,at:-1}
    for(let k=i+1;k<j;k++){
       let r=Math.min(scores[i][k].q,scores[k][j].q,cost(i,k,j))
       if(r>Z.q){Z.q=r;Z.at=k}
    }
 }
 function partition(i,j){
   if(j-i<2)return
   let k=scores[i][j].at;assert(k>=0,'UV tessellation '+H+' '+i+' '+j)
   tri.push([i,k,j]);partition(i,k);partition(k,j)
 }
 partition(0,count-1)
 return tri
}

function adjust98(list){
 let changes=[]
 for(let [i,f]of list.entries()){
    let a=ar(f.uv),h=ar(f.uv.map(x=>x.map(Math.f16round)))
    if(a*h>0&&Math.abs(h)>2.1e-9&&Math.abs(a)>2.1e-9)continue
    let n=unit(cross(sub(f.xyz[1],f.xyz[0]),sub(f.xyz[2],f.xyz[0])))
    let T=adjust93(f.xyz.map((p,j)=>({p,uv:f.uv[j]})),n,Math.sign(a),'patch')
    assert(T,'cannot adjust '+i+' '+JSON.stringify({a,h,uv:f.uv}))
    let u=T.out[0],uv=f.xyz.map(p=>u.uv[u.xyz.indexOf(p)])
    let delta=Math.max(...f.uv.map((p,j)=>Math.hypot(...sub(p,uv[j]))))
    list[i]={...f,uv,orig:undefined};changes.push({index:i,was:f.origin_index,delta})
 }
 return changes
}

function mip109(tex,k){
 if(k===1)return tex
 let {W,H,c,colors}=tex,d=new Uint8ClampedArray(colors.length/(k*k))
 for(let y=0;y<H;y+=k)for(let x=0;x<W;x+=k){
   let i=c*(x/k+y/k*(W/k))
   for(let j=0;j<c;j++){
     let q=0
     for(let dx=0;dx<k;dx++)for(let dy=0;dy<k;dy++)q+=colors[(x+dx+(y+dy)*W)*c+j]
     d[i+j]=q/(k*k)
   }
 }
 return {colors:d,W:W/k,H:H/k,c}
}
function filter109(tex){
 return (f,a,b)=>{let x=f.uv[0],y=f.uv[1],z=f.uv[2];return sample52(tex,x[0]*(1-a-b)+y[0]*a+z[0]*b,x[1]*(1-a-b)+y[1]*a+z[1]*b,3)>127.5}
}
function win109(m,w,t){
 let B=scene32(m),test=t?filter109(t):null,n=0,visible=0,over=0,back=0,clear=0,fractions=[],D=[]
 for(let g of groupFaces(w)){
    let count=0,k=0
    for(let f of g.arr)for(let i=0;i<18;i++)for(let j=0;j<18-i;j++){
       let a=(i+.231)/18,b=(j+.416)/18
       let p=rayBlend32(f.xyz,b,1-a-b)
       let d=B.intersect(p,mul(f.n,-1),.202,test).d,h=B.intersect(p,f.n,.395,test).i<0
       if(d>.0009&&d<=.201){back++;if(d<.051)clear++}
       else if(h)over++
       n++;count++;D.push(d)
       if(h){visible++;k++}
    }
    fractions.push(k/count)
 }
 return {panes:fractions.length,n,visible,over,back,clear,min:Math.min(...fractions),hidden:fractions.filter(x=>!x).length,depth_m:quant(D,[0,.5,.95,1],7)}
}

function equad111(out,P,n,uv,section){
 let good=dot(cross(sub(P[1],P[0]),sub(P[2],P[0])),n)>0
 for(let i=1;i<P.length-1;i++){
    let S=good?[0,i,i+1]:[0,i+1,i]
    out.push({xyz:S.map(j=>P[j]),uv:S.map(j=>uv[j]),section})
 }
}
function ebridge111(out){
 for(let sign of [-1,1]){
    let front=sign<0?-9.55:-4.95,rear=front-sign*.428
    const n=[0,sign,0],a=[[-24.85,4.2],[-20.85,4.2],[-20.85,6],[-24.85,6]],b=[[-24,4.55],[-21.7,4.55],[-21.7,5.55],[-24,5.55]]
    const ndx=[0,1,2,3],offset=[.001,.001],UV=([x,z])=>[.001+.06225*(sign<0?(x+24.85):(-20.85-x)),.001+.06225*(z-4.2)]
    for(let j of ndx){
       let k=(j+1)%4,P=[a[j],a[k],b[k],b[j]]
       equad111(out,P.map(([x,z])=>[x,front,z]),n,P.map(UV),'west')
       let [x,z]=b[j],[X,Z]=b[k],M=[z-Z,0,X-x],d=Math.hypot(...M)*.06225,h=.428*.06225
       let Q=[[x,front,z],[X,front,Z],[X,rear,Z],[x,rear,z]]
       equad111(out,Q,M,[[0,0],[d,0],[d,h],[0,h]].map(p=>plus(p,offset,1)),'west')
    }
 }
}
function eCovered111(G,skip){
 let M=new Map,boxes=[],d=2
 for(let g of G){
   if(g.arr.length!==12||g.first===skip||g.arr.some(f=>Math.max(...f.n.map(Math.abs))<.9999999))continue
   let [a,b]=bbox(g)
   if(!g.arr.every(f=>f.xyz.every(p=>p.every((x,i)=>Math.min(Math.abs(a[i]-x),Math.abs(b[i]-x))<.00004))))continue
   let vol=g.arr.reduce((s,f)=>s+dot(sub(f.xyz[0],a),f.n)*f.area/3,0)
   if(Math.abs(vol/(b[0]-a[0])/(b[1]-a[1])/(b[2]-a[2])-1)>.0009)continue
   for(let i=Math.floor(a[0]/d);i<=Math.floor(b[0]/d);i++)for(let j=Math.floor(a[1]/d);j<=Math.floor(b[1]/d);j++){
     let k=i*1000+j
     if(!M.has(k))M.set(k,[])
     M.get(k).push([a,b,g.first])
   }
   boxes.push(g.first)
 }
 return (f,g)=>{
    let [x,y]=f.xyz[0],L=M.get(Math.floor(x/d)*1000+Math.floor(y/d))
    if(!L)return false
    for(let [a,b,i]of L){
      if(i===g)continue
      if(f.xyz.every(p=>p.every((q,j)=>q>=a[j]+.00005&&q<=b[j]-.00005)))return true
      if(f.xyz.every(p=>p.every((q,j)=>q>=a[j]-.000014&&q<=b[j]+.000014))&&f.xyz.every(p=>p.every((q,j)=>q+f.n[j]*.0002>=a[j]-.000012&&q+f.n[j]*.0002<=b[j]+.000012))&&
      f.xyz.some(p=>p.every((q,j)=>q+f.n[j]*.0002>a[j]+.00002&&q+f.n[j]*.0002<b[j]-.00002)))return true
    }
    return false
 }
}
function outside111(m,w,angles){
 let F=planes(m),W=planes(w),G=groupFaces(w),of=W.map((v,i)=>G.find(g=>g.arr.includes(v))?.first)
 let R={};for(let g of G)R[g.first]={hits:0,seen:0,angles:0,best:[0],xu:Infinity,xv:-Infinity,zu:Infinity,zv:-Infinity}
 for(let a of angles){
    let cam=camera34(a),r=screen52(m,cam,{front:true}),z=screen52(w,cam,{front:true}),count={}
    for(let i=0;i<r.depth.length;i++){
      if(z.ids[i]<0)continue
      let id=of[z.ids[i]],q=R[id];q.hits++
      if(z.depth[i]<r.depth[i]+.0001)continue
      let p=plus(plus(plus(cam.origin,cam.x,((i%cam.W+.421)/cam.W-.5)*cam.w),cam.y,((Math.floor(i/cam.W)+.637)/cam.H-.5)*cam.h),cam.view,z.depth[i])
      let x=Math.abs(W[z.ids[i]].n[0])>.95?p[1]:p[0]
      q.xu=Math.min(q.xu,x);q.xv=Math.max(q.xv,x);q.zu=Math.min(q.zu,p[2]);q.zv=Math.max(q.zv,p[2])
      q.seen++;count[id]=(count[id]||0)+1
    }
    for(let [id,t]of Object.entries(count)){
       let q=R[id];q.angles++
       if(t>q.best[0])q.best=[t,cam.az,cam.el]
    }
 }
 for(let v of Object.values(R))if(!v.seen){v.xu=v.xv=v.zu=v.zv=null}
 return R
}
function round111(){
 return [0,12,25,40,58,74].flatMap(el=>Array.from({length:16},(_,j)=>({az:j*22.5,el,w:75,origin:[0,0,12],W:446,H:337})))
}
function exterior111(M,R,L,config){
 let {origin,w,W,H,rings}=config,lists=[],sum=[],changed={}
 const cams=rings.flatMap(el=>Array.from({length:8},(_,j)=>({az:j*45,el,w,W,H,origin})))
 const nearIndex=0
 function report(m,s,cam,j){
    let test=m.mask?(u,v)=>m.mask.masked(u,v):null
    let body=screen52(m,cam,{front:true,cut:test}),windows=screen52(s,cam,{front:true})
    let k=sum[j]??={probes:0,culledDepthLoss:0,culledMissing:0,occluded:0,peak:0,first:[]}
    let two=screen52(m,cam,{cut:test})
    for(let i=0;i<body.depth.length;i++){
       let d=two.depth[i]-body.depth[i]
       if(two.ids[i]>=0)k.probes++
       if(!(d>.002))continue
       if(body.ids[i]<0)k.culledMissing++
       else{k.culledDepthLoss++;k.peak=Math.max(k.peak,d)}
       if(k.first.length<4)k.first.push([two.ids[i],body.ids[i],cam.az,cam.el,Number.isFinite(d)?+d.toFixed(5):'miss'])
    }
    return {body,windows}
 }
 for(let [idx,c] of cams.entries()){
    let cam=camera34(c),A=[]
    for(let j=0;j<M.length;j++){
       if(idx%2&&L[j]==='near')continue
       A[j]=report(M[j],R[j],cam,j)
    }
    let row={cam:c}
    for(let [j,k]of [[0,1],[2,3],[4,5],[0,2],[1,3],[2,4],[3,5],[3,4]]){
       if(!A[j]||!A[k])continue
       const id=''+j+k,v=A[j].body,g=A[k].body
       row[id]={body:screen35(A[j],A[k],false),window:screen35(A[j],A[k],true)}
       if(j%2||k!==j+1)continue
       let info=changed[id]??={disappeared:0,retreated:0,advanced:0,opened:0,peak:0,first:[]}
       for(let i=0;i<v.depth.length;i++){
          let delta=v.depth[i]-g.depth[i]
          if(v.ids[i]<0&&g.ids[i]>=0)info.opened++
          else if(delta>.002){
             if(g.ids[i]<0)info.disappeared++
             else{info.retreated++;info.peak=Math.max(info.peak,delta)}
             if(info.first.length<9)info.first.push([v.ids[i],g.ids[i],cam.az,cam.el,Number.isFinite(delta)?+delta.toFixed(5):'miss'])
          }else if(delta<-.002)info.advanced++
       }
    }
    lists.push(row)
 }
 let stats={}
 for(let id of Object.keys(lists[0]))if(id!=='cam'){
    let records=lists.filter(v=>v[id])
    stats[id]={n:records.length}
    for(let tag of ['body','window']){
       let row=records.map(v=>v[id][tag])
       stats[id][tag]={iou:p35(row.map(r=>r.iou).filter(x=>x!=null)),gt_1m:row.reduce((s,r)=>s+r.gt_1m,0),meanError:p35(row.map(r=>r.mean_abs_m).filter(x=>x!=null))}
    }
 }
 return {stats,sum,changed,lists}
}
function fastViews111(m,config,want){
 const N=planes(m).length,X=new Float64Array(9*N)
 for(let f of planes(m))for(let j=0;j<3;j++){
   let p=f.xyz[j],o=f.f*9+3*j
   X[o]=p[0];X[o+1]=p[1];X[o+2]=p[2]
 }
 let back=0,missing=0,probes=0,ang=[],issues={},B=0
 for(let c of config){
   let cam=camera34(c),{origin,view,W,H,w,h,x,y}=cam
   let HN=H*W,F=new Float64Array(HN).fill(-1e6),R=new Float64Array(HN).fill(-1e6),front=new Int32Array(HN).fill(-1),rev=new Int32Array(HN).fill(-1)
   let C0=x[0]*W/w,C1=x[1]*W/w,C2=x[2]*W/w,C3=W/2-.421-dot(x,origin)*W/w
   let Q0=y[0]*H/h,Q1=y[1]*H/h,Q2=y[2]*H/h,Q3=H/2-.637-dot(y,origin)*H/h
   let J0=view[0],J1=view[1],J2=view[2],J3=dot(view,origin)
   for(let t=0,i=0;t<N;t++,i+=9){
     let a=X[i],b=X[i+1],d=X[i+2],x0=a*C0+b*C1+d*C2+C3,y0=a*Q0+b*Q1+d*Q2+Q3
     let u=X[i+3]-a,v=X[i+4]-b,e=X[i+5]-d,l=X[i+6]-a,k=X[i+7]-b,r=X[i+8]-d
     let ax=u*C0+v*C1+e*C2,ay=u*Q0+v*Q1+e*Q2,bx=l*C0+k*C1+r*C2,by=l*Q0+k*Q1+r*Q2,D=ax*by-bx*ay
     if(Math.abs(D)<1.e-10)continue
     let xs=Math.max(0,Math.ceil(x0+Math.min(0,ax,bx)-1.e-7)),xe=Math.min(W-1,Math.floor(x0+Math.max(0,ax,bx)+1.e-7))
     if(xs>xe)continue
     let ys=Math.max(0,Math.ceil(y0+Math.min(0,ay,by)-1.e-7)),ye=Math.min(H-1,Math.floor(y0+Math.max(0,ay,by)+1.e-7))
     if(ys>ye)continue
     let z0=a*J0+b*J1+d*J2-J3,az=u*J0+v*J1+e*J2,bz=l*J0+k*J1+r*J2
     let ids=D>0?front:rev,A=D>0?F:R
     for(let row=ys;row<=ye;row++)for(let col=xs;col<=xe;col++){
        let g=((col-x0)*by-(row-y0)*bx)/D,j=(ax*(row-y0)-ay*(col-x0))/D
        if(g< -1.e-8||j< -1.e-8||g+j>1.00000001)continue
        let z=z0+g*az+j*bz,at=row*W+col
        if(z>A[at]){A[at]=z;ids[at]=t}
     }
   }
   let k=0,miss=0
   for(let i=0;i<HN;i++){
     if(F[i]<-1.e5&&R[i]<-1.e5)continue
     probes++
     if(R[i]<F[i]+.0003)continue
     k++;let id=rev[i],drop=front[i]===-1
     if(drop)miss++
     let q=issues[id]??={n:0,lost:0,max:0,example:[]}
     q.n++
     if(drop)q.lost++
     else q.max=Math.max(q.max,R[i]-F[i])
     if(!q.example.length){
       let p=plus(plus(plus(cam.origin,cam.x,((i%W+.421)/W-.5)*w),cam.y,((Math.floor(i/W)+.637)/H-.5)*h),cam.view,R[i])
       q.example=[cam.az,cam.el,nd(p,5),front[i]]
     }
   }
   back+=k;missing+=miss
   ang.push([c.az,c.el,k,miss])
 }
 let sorted=Object.entries(issues).sort((a,b)=>b[1].n-a[1].n)
 return {views:config.length,back,missing,probes,ang,cases:sorted.length,top:sorted.slice(0,want||10)}
}
function sweep111(n=24,zs=[0,10,23,36,50,67,84],width=72,origin=[0,0,12],W=558,H=468){
 return zs.flatMap(el=>Array.from({length:n},(_,i)=>({az:i*360/n,el,w:width,origin,W,H})))
}
function eLocal111(n=12){
 let A=[]
 for(let x of [-14.85,-1.85,16.15])for(let az of [39,75,100,114,135,168,201,232,252,272,304,328])for(let el of [4,18,36,54,72]){
    A.push({az,el,w:14,W:390,H:390,origin:[x,-14,19]})
 }
 return A
}
function clEffect118(m,test,w,proposed,p,sweep){
 let out={},hidden=0,retained=0,visible=0,blocked=0,moved=0,newly=0,f0=[],f1=[]
 for(let g of groupFaces(w)){
    out[g.first]={visible:0,lost:0,newly:0,max:0,where:null}
    for(let f of g.arr)f0[f.f]=g.first
 }
 for(let row of p.info)for(let i=row.start;i<row.start+row.faces;i++)f1[i]=row.id
 for(let c of sweep){
    let cam=camera34(c),s=screen52(m,cam,{front:true}),t=screen52(test,cam,{front:true}),a=screen52(w,cam,{front:true}),b=screen52(proposed,cam,{front:true}),V={}
    for(let i=0;i<a.ids.length;i++){
       let ia=a.ids[i],ib=b.ids[i],A=ia>=0&&a.depth[i]>=s.depth[i]+.0001,B=ib>=0&&b.depth[i]>=t.depth[i]+.0001
       if(A){
          let k=f0[ia],v=out[k]
          visible++;v.visible++
          if(!B||f1[ib]!==k){
             v.lost++;V[k]=(V[k]||0)+1
             if(B)moved++
             else blocked++
          }else retained++
       }
       if(B&&(!A||f0[ia]!==f1[ib])){out[f1[ib]].newly++;newly++}
    }
    for(let [k,n]of Object.entries(V))if(n>out[k].max){out[k].max=n;out[k].where=[c.az,c.el]}
 }
 return {visible,retained,blocked,moved,newly,results:out}
}
function edge111(m){
 let E=new Map()
 for(let f of planes(m))for(let i=0;i<3;i++){
   let a=f.v[i],b=f.v[(i+1)%3],id=Math.min(a,b)*1e6+Math.max(a,b);if(!E.has(id))E.set(id,[])
   E.get(id).push([a<b?1:-1,f.f])
 }
 return [...E.values()].filter(h=>h.length===2&&h[0][0]===h[1][0]).map(q=>q.map(([z,i])=>[i,nd(planes(m)[i].xyz.flat(),4),nd(planes(m)[i].n,3)]))
}
function eCheck111(m,w){
 const p=win109(m,w,null),c=segments52(m,w),r=paneMeets14(w)
 return {p,contacts:compactContact67(m),windowUV:aq72(w),contactsWin:compactContact67(w),crossings:c.length,glass:r.length}
}

function standardTail(d,doc){
 let end=doc.nodes.at(-1).end,at=end+(doc.version>=7500?25:13),base=at+20,pad=16-base%16
 assert(d.length===base+pad+140&&u32(d,d.length-140)===doc.version,'FBX padding')
 assert(d.subarray(end,at).every(x=>x===0)&&d[at]===250&&d[at+1]===188&&d[at+15]===126)
 assert(d.subarray(at+16,d.length-140).every(x=>x===0),'footer fill')
 return pad
}

const ascii=s=>Uint8Array.from(s,c=>c.charCodeAt(0))
const w32=(a,i,x)=>{a[i]=x;a[i+1]=x>>>8;a[i+2]=x>>>16;a[i+3]=x>>>24},w16=(a,i,x)=>{a[i]=x;a[i+1]=x>>>8}
const be32=(a,i,x)=>{a[i]=x>>>24;a[i+1]=x>>>16;a[i+2]=x>>>8;a[i+3]=x}

const zwrite=(d,level=9)=>new Uint8Array(deflateSync(d,{level}))
function rebuild5(d,doc,update,level=9){
 const wide=doc.version===7500,nt=wide?25:13,sz=wide?8:4,A=[d.subarray(0,27)];let off=27
 function add(b){A.push(b);off+=b.length}
 function walk(g){
    const i=g.begin,a=d.slice(i,i+nt+d[i+nt-1]),p0=i+a.length,p1=p0+u32(d,i+sz*2)
    add(a)
    let edit=update(g)
    if(edit==null)add(d.subarray(p0,p1))
    else if(edit instanceof Uint8Array){add(edit);w32(a,sz*2,edit.length)}
    else{
       assert(g.props.length===1&&edit.BYTES_PER_ELEMENT&&(edit instanceof Float64Array&&d[p0]===100||edit instanceof Int32Array&&d[p0]===105||edit instanceof Float32Array&&d[p0]===102),'type '+g.name)
       let raw=new Uint8Array(edit.buffer,edit.byteOffset,edit.byteLength),B=d.slice(p0,p0+13),encode=raw.length>128
       let u=encode?zwrite(raw,level):raw;w32(B,1,edit.length);w32(B,5,+encode);w32(B,9,u.length)
       add(B);add(u);w32(a,sz*2,13+u.length)
    }
    for(let h of g.nodes)walk(h)
    let end=g.nodes.length?g.nodes.at(-1).end:p1
    assert(g.end===end||g.end===end+nt,'node tail '+g.name)
    add(d.subarray(end,g.end));w32(a,0,off)
 }
 for(let g of doc.nodes)walk(g)
 let E=doc.nodes.at(-1).end
 add(d.subarray(E,E+nt+20))
 let pad=16-off%16
 add(new Uint8Array(pad));add(d.subarray(d.length-140))
 return link32(A)
}

// Preserve the original FBX object, connections, axes and images. Replace only mesh arrays.
function writeMesh(src,list){
 const g=src.g,doc=src.doc,tangent=val(g,"LayerElementTangent/Tangents"),binormal=val(g,"LayerElementBinormal/Binormals")
 const m=list.length*3
 const T=new Int32Array(m),N=new Int32Array(m),U=new Int32Array(m)
 const tangents=tangent?new Float64Array(m*3):null,bitangents=tangent?new Float64Array(m*3):null
 const positions=[],normals=[],uv=[],pids=new Map,nids=new Map,uids=new Map,edges=new Map
 const idx=(map,A,key,v)=>{let id=map.get(key);if(id===undefined){id=map.size;map.set(key,id);for(let a of v){assert(Number.isFinite(a));A.push(a)}}return id}
 function local(p){let a=src.axis,u=[0,0,0];for(let i=0;i<3;i++)u[a.p[i]]=p[i]*a.sign[i];return u}
 function key(v){return v.join(',')}
 function tangentPair(n,e1,e2,delta1,delta2){
   const det=delta1[0]*delta2[1]-delta1[1]*delta2[0]
   assert(Math.abs(det)>1.e-13,'zero UV area')
   let tangent=mul(sub(mul(e1,delta2[1]),mul(e2,delta1[1])),1/det)
   let tx=unit(plus(tangent,n,-dot(tangent,n)))
   return [local(tx),local(mul(cross(n,tx),Math.sign(det)))]
 }
 for(let i=0;i<list.length;i++){
    let f=list[i],A=f.xyz,B=f.uv,P=3*i
    let e1=sub(A[1],A[0]),e2=sub(A[2],A[0]),normal=unit(cross(e1,e2))
    let d1=sub(B[1],B[0]),d2=sub(B[2],B[0])
    for(let j=0;j<3;j++){
       let k=P+j,p=A[j],n=f.nrm?f.nrm[j]:normal
       let v=f.v&&Number.isSafeInteger(f.v[j])?'s'+f.v[j]:'c'+(f.section??'all')
       let u=B[j],ns=local(n)
       T[k]=idx(pids,positions,v+'/'+key(p),local(p))
       N[k]=idx(nids,normals,key(ns),ns)
       U[k]=idx(uids,uv,key(u),u)
       if(tangent){
          if(f.orig!=null&&f.nrm){
             tangents.set(idx3(tangent,3*f.orig+j),k*3)
             bitangents.set(idx3(binormal,3*f.orig+j),k*3)
          }else{
             let [tx,ty]=tangentPair(n,e1,e2,d1,d2)
             tangents.set(tx,k*3);bitangents.set(ty,k*3)
          }
       }
    }
    for(let j=0;j<3;j++){
       let a=T[P+j],b=T[P+(j+1)%3],v=Math.min(a,b)*m+Math.max(a,b)
       assert(a!==b,'zero edge')
       if(!edges.has(v))edges.set(v,P+j)
    }
    T[P+2]=~T[P+2]
 }
 let vars=new Map
 const set=(path,q)=>{let h=node(g,path);assert(h&&h.props.length===1,'missing array '+path);vars.set(h,q)}
 set("Vertices",Float64Array.from(positions));set("PolygonVertexIndex",T);set("Edges",Int32Array.from(edges.values()))
 set("LayerElementNormal/Normals",Float64Array.from(normals));set("LayerElementNormal/NormalsIndex",N)
 set("LayerElementUV/UV",Float64Array.from(uv));set("LayerElementUV/UVIndex",U)
 if(tangent){set("LayerElementTangent/Tangents",tangents);set("LayerElementBinormal/Binormals",bitangents)}
 let material=val(g,"LayerElementMaterial/Materials")
 if(material&&material.length>1){
    assert(material.every(v=>v===material[0]),'multiple materials')
    set("LayerElementMaterial/Materials",new Int32Array(list.length).fill(material[0]))
 }
 const bytes=rebuild5(src.bytes,doc,n=>vars.get(n)),sha=shaFile(bytes)
 let arrays=readMesh(bytes)
 assert(arrays.length===1&&arrays[0].doc.version===doc.version)
 let ref={...src.ref,bounds:limits(positions).map((p,i)=>p),bytes:bytes.length,sha,triangles:list.length}
 const L=ref.bounds
 ref.bounds=[0,1].map(i=>src.axis.p.map((j,k)=>L[src.axis.sign[k]>0?i:1-i][j]*src.axis.sign[k]))
 let r=oriented33({...arrays[0],f:src.f,ref,bytes,sha})
 standardTail(bytes,r.doc)
 check35(r.axis.tr,src.axis.tr,'axis')
 check35(images34(r),src.ref.images,'images')
 recheck67(list,r)
 return r
}

function pngChunk(name,b){
 let a=new Uint8Array(12+b.length);a.set(ascii(name),4);a.set(b,8);be32(a,0,b.length);be32(a,b.length+8,crc32(a.subarray(4,b.length+8)));return a
}
function pngBytes5(W,H,colors,c){
 const pitch=W*c,raw=new Uint8Array(H*(pitch+1)),rows=Array.from({length:5},()=>new Uint8Array(pitch))
 const score=n=>n>127?256-n:n
 for(let i=0;i<H;i++){
    let scores=[0,0,0,0,0]
    for(let k=0;k<pitch;k++){
       const g=i*pitch+k,a=k<c?0:colors[g-c],b=i?colors[g-pitch]:0,d=k>=c&&i?colors[g-pitch-c]:0,v=colors[g],px=Math.abs(b-d),py=Math.abs(a-d),pz=Math.abs(a+b-2*d)
       scores[0]+=score(rows[0][k]=v)
       scores[1]+=score(rows[1][k]=(v-a)&255)
       scores[2]+=score(rows[2][k]=(v-b)&255)
       scores[3]+=score(rows[3][k]=(v-((a+b)>>>1))&255)
       scores[4]+=score(rows[4][k]=(v-(px<=py&&px<=pz?a:py<=pz?b:d))&255)
    }
    let best=0
    for(let t of [2,1,3,4])if(scores[t]<scores[best])best=t
    raw[i*(pitch+1)]=best;raw.set(rows[best],i*(pitch+1)+1)
 }
 return raw
}
function png4(W,H,colors,c=3){
 assert(colors.length===W*H*c&&(c===3||c===4))
 const header=new Uint8Array(13);be32(header,0,W);be32(header,4,H);header[8]=8;header[9]=c===3?2:6
 const raw=pngBytes5(W,H,colors,c),z=zwrite(raw,8)
 return link32([Uint8Array.of(137,80,78,71,13,10,26,10),pngChunk("IHDR",header),pngChunk("IDAT",z),pngChunk("IEND",new Uint8Array)])
}
// Write to memory and verify the actual exported arrays. Different DEFLATE
// versions can give different streams for the same array or filtered row.
function verifyWriter(source,plan,trial){
 const m=writeMesh(source,plan)
 let paths=['Vertices','PolygonVertexIndex','Edges','LayerElementNormal/Normals','LayerElementNormal/NormalsIndex','LayerElementUV/UV','LayerElementUV/UVIndex','LayerElementTangent/Tangents','LayerElementBinormal/Binormals','LayerElementMaterial/Materials']
 for(let k of paths){
    const a=val(m.g,k),b=val(trial.g,k)
    if(a==null&&b==null)continue
    assert(a.constructor===b.constructor&&a.length===b.length&&a.every((x,i)=>x===b[i]),m.f+' regenerated '+k)
 }
}
function verifyMaps(info,b,texture,ss){
 let files={}
 for(let [tag,out]of Object.entries(b.result)){
    const name=info.base+'_LOD2_'+tag+'.png',loaded=texture(tag,true)
    let id=shaFile(out),png=png4(loaded.W,loaded.H,out,loaded.c)
    assert(id===shaFile(loaded.colors)&&id===shaFile(png34(png).colors),'re-bake '+name)
    files[tag]={sha:info.final[name],bytes:info.changed[name].bytes,pixels:id}
 }
 return {info:files,stats:b.stats,ss}
}
// Record the opaque apertures in source coordinates. A reveal consists
// of four orthogonal frame pieces or one straight mullion or spandrel.
function urPanes121(m,w,dest=w,policy='matched'){
 let G=groupFaces(m),Q=groupFaces(w),K=groupFaces(dest),C=segments52(m,w),by=[],row=[],ids=new Map(),plan=[],list=[]
 for(let g of G)for(let f of g.arr)by[f.f]=g
 for(let g of Q)for(let f of g.arr)row[f.f]=g.first
 for(let c of C){
   let k=row[c.win]
   if(!ids.has(k))ids.set(k,new Set)
   ids.get(k).add(by[c.body])
 }
 assert(Q.length===33&&K.length===33,'pane count')
 function crop(r,l,h){
    return r.flatMap(([a,b])=>{
       if(h<=a||l>=b)return [[a,b]]
       let o=[]
       if(l>a+.0001)o.push([a,l])
       if(b>h+.0001)o.push([h,b])
       return o
    })
 }
 const pad=.0016
 for(let [j,g]of K.entries()){
    const id=g.first,near=Q[j]
    let [l,h]=bbox(near),[L,H]=bbox(g),[A,B]=limits(g.arr.flatMap(f=>f.uv.flat()),2),sgn=g.arr[0].n[1]>0?-1:1
    assert(id===near.first&&g.arr.length===2&&Math.abs(g.arr[0].n[1])>.99999&&[0,2].every(i=>Math.abs(l[i]-L[i])<.0001&&Math.abs(h[i]-H[i])<.0001))
    let x=[[L[0],H[0]]],z=[[L[2],H[2]]],cuts=[]
    if(policy!=='tower'||id<4)for(let part of ids.get(id)||[]){
        let [a,b]=bbox(part),size=part.arr.length
        assert(part.arr.every(f=>Math.max(...f.n.map(Math.abs))>.99999),'oblique frame '+id)
        if(size===48){
           const dims=i=>[...new Set(part.arr.flatMap(f=>f.xyz.map(p=>Math.round(p[i]*10000)/10000)))].sort((r,s)=>r-s)
           const u=dims(0),v=dims(2)
           assert(u.length===4&&v.length===4,'ring '+part.first)
           x=crop(crop(x,-Infinity,u[1]+pad),u[2]-pad,Infinity)
           z=crop(crop(z,-Infinity,v[1]+pad),v[2]-pad,Infinity)
        }else{
           assert(size===12,'not a box '+part.first)
           if(a[0]<=l[0]+.0001&&b[0]>=h[0]-.0001)z=crop(z,a[2]-pad,b[2]+pad)
           else if(a[2]<=l[2]+.0001&&b[2]>=h[2]-.0001)x=crop(x,a[0]-pad,b[0]+pad)
           else throw Error('partial cover '+part.first)
        }
        cuts.push(part.first)
    }
    let start=list.length,area=0
    if(!cuts.length){
       for(let f of g.arr)list.push({xyz:f.xyz,uv:f.uv,section:'pane'+id})
       area=g.arr.reduce((s,f)=>s+f.area,0)
    }else for(let [a,b]of x)for(let [c,d]of z){
       let ua=X=>A[0]+(sgn>0?X-L[0]:H[0]-X)*(B[0]-A[0])/(H[0]-L[0])
       let va=Z=>A[1]+(Z-L[2])*(B[1]-A[1])/(H[2]-L[2])
       function pt(X,Z){
          for(let f of g.arr){
             let [[x0,y0,z0],[x1,y1,z1],[x2,y2,z2]]=f.xyz
             let det=(x1-x0)*(z2-z0)-(x2-x0)*(z1-z0)
             let r=((X-x0)*(z2-z0)-(x2-x0)*(Z-z0))/det,s=((x1-x0)*(Z-z0)-(X-x0)*(z1-z0))/det
             if(Math.min(r,s,1-r-s)<-.0001)continue
             return {p:rayBlend32(f.xyz,r,s),q:rayBlend32(f.uv,r,s).map(Math.fround)}
          }
          throw Error('unmapped window '+id)
       }
       let u=sgn>0?a:b,v=sgn>0?b:a,A0=pt(u,c),A1=pt(v,c),B1=pt(v,d),B0=pt(u,d)
       area+=(b-a)*(d-c)
       for(let k of [[A0,A1,B1],[A0,B1,B0]]){
          list.push({xyz:k.map(p=>p.p),uv:k.map(p=>p.q),section:'pane'+id+'s'+list.length})
       }
    }
    assert(area>.015&&list.length>start,'empty pane '+id)
    plan.push({id,start,faces:list.length-start,dx:0,x,z,cuts,area})
 }
 return {info:plan,list}
}
function urBody121(m,prune=true){
 let terrace=urTerrace121(m,groupFaces(m).some(g=>g.first===5245)?0:1),fs=planes(m),G=groupFaces(m),owner=[],arr=[],dropped=0,degenerate=0
 let seat=new Map,hidden=0
 for(let g of G){
    let [l,h]=bbox(g)
    if(l[1]<-41||h[1]>=-40.4701)continue
    assert(l[0]>=-24.2&&h[0]<=24.2&&l[2]>.1&&h[2]<13.3,'envelope '+g.first)
    assert(g.arr.every(f=>f.xyz.every(p=>Math.min(Math.abs(p[1]-l[1]),Math.abs(p[1]-h[1]),Math.abs(p[1]+40.61))<.0001)),'multiple lifts '+g.first)
    seat.set(g.first,h[1])
 }
 // Stop the stays inside the lamp caps, away from the exposed conical surfaces.
 const brackets=G.filter(g=>g.arr.length===20&&Math.abs(bbox(g)[0][2]-2.5675)<.00001&&Math.abs(bbox(g)[1][2]-3.0415)<.00001&&bbox(g)[1][1]<-41)
 assert(brackets.length===8,'lamp stays')
 const stays=new Set(brackets.map(g=>g.first))
 const covered=eCovered111(G,-1)
 for(let g of G)for(let f of g.arr)owner[f.f]=g.first
 for(let f of fs){
    if(terrace.M.has(f.f)){arr.push(...terrace.M.get(f.f));continue}
    let q=face33(m,f)
    if(stays.has(owner[f.f])){
       q.xyz=q.xyz.map(([x,y,z])=>[x,y,z<2.8?2.6045:3.012])
       // The upper end is fully inside the existing cap. Keep the original indices, directions and UVs.
       if(f.n[2]>.99999){hidden++;continue}
       assert(dot(unit(cross(sub(q.xyz[1],q.xyz[0]),sub(q.xyz[2],q.xyz[0]))),f.n)>.99999,'stay direction')
       delete q.orig
    }
    if(prune&&!seat.has(owner[f.f])&&covered(f,owner[f.f])){dropped++;continue}
    if(seat.has(owner[f.f])){
       let u=seat.get(owner[f.f]),R=f.xyz.map(p=>Math.abs(p[1]-u)<.0001)
       if(R.every(Boolean)){assert(f.n[1]>.9999,'joint '+f.f);hidden++;continue}
       if(R.some(Boolean)){
           q.xyz=q.xyz.map(([x,y,z],j)=>R[j]?[x,-40.468,z]:[x,y,z])
           let [a,b,c]=q.xyz
           assert(dot(f.n,unit(cross(sub(b,a),sub(c,a))))>.99999,'return '+f.f)
           delete q.orig;delete q.nrm
       }
    }
    q.origin_index=f.f
    arr.push(q)
 }
 let s=scrub94(arr)
 let list=s.out.filter(f=>{
    let [a,b,c]=f.xyz.map(p=>p.map(Math.fround))
    if(Math.hypot(...cross(sub(b,a),sub(c,a)))>2.e-10)return true
    assert(f.section==='trim','source normal')
    degenerate++;return false
 })
 for(let f of list)if(f.section==='trim'&&f.origin_index!=null)f.section='trim'+owner[f.origin_index]
 // Remove a triangle only with a matching hidden contact across the full surface.
 let fs0=planes(surfaces15(list)),area=fs0.map(()=>0),opp=contact11(surfaces15(list)),groups={}
 for(let [i,j,tag,a]of opp.examples){
    if(tag==='opposite'){area[i]+=a;area[j]+=a}
 }
 let internal=0,net=0
 list=list.filter((f,i)=>{
    if(area[i]>0&&Math.abs(area[i]/fs0[i].area-1)<.00001){
       let id=owner[f.origin_index]
       internal++;net+=area[i];groups[id]=(groups[id]||0)+1
       return false
    }
    return true
 })
 let fix=adjust98(list)
 return {out:list,groups,stats:{terrace:terrace.info,anchored:seat.size,hidden,internal,net,dropped,degenerate,fix:fix.length},fix,passes:s.passes}
}
// Support every original side ring between the cup and the cap. Offset only
// the glass, which crossed four post stays. Preserve UV corners and Z throughout.
function urLamp121(m,g,keep=false){
 let G=groupFaces(m),parts=groupFaces(g),draw=[],checks=[]
 for(let a of parts){
    let [l,h]=limits(a.arr.flatMap(f=>f.xyz.flat())),C=mul(add(l,h),.5)
    let stays=G.filter(q=>q.arr.length===20&&q.arr.every(f=>f.xyz.every(p=>Math.abs(p[0]-C[0])<.32&&Math.abs(p[1]-C[1])<.18&&Math.abs(p[2]-C[2])<.25)))
    let sides=a.arr.filter(f=>Math.abs(f.n[2])<.01),lines=sides.filter((v,i)=>!sides.slice(0,i).some(w=>dot(v.n,w.n)>.99999))
    assert(stays.length===4&&lines.length===10&&sides.length===20)
    let info=lines.map(f=>({n:f.n,h:dot(f.n,sub(f.xyz[0],C)),factor:.879}))
    let cert=[]
    for(let r of stays){
       let V=r.arr.flatMap(f=>f.xyz),opts=info.map(({n,h},j)=>{
           let lo=Math.min(...V.map(p=>dot(n,sub(p,C))))
           return {j,lo,factor:(lo-.0016)/h}
       })
       opts.sort((u,v)=>v.factor-u.factor||u.j-v.j)
       let e=opts[0]
       assert(e.factor>.72&&e.factor<.90,'post stay '+r.first)
       info[e.j].factor=Math.min(info[e.j].factor,e.factor)
       cert.push({id:r.first,...e})
    }
    let coords=p=>{
       let t=sub(p,C),xy=[t[0],t[1],0],scale=Math.min(...info.map(q=>dot(q.n,xy)>1.e-7?q.h*q.factor/dot(q.n,xy):Infinity))
       assert(scale>.72&&scale<.881)
       return [C[0]+t[0]*scale,C[1]+t[1]*scale,p[2]]
    }
    let list=(keep?a.arr:sides).map(f=>({xyz:f.xyz.map(coords),uv:f.uv,section:'lamp'+a.first}))
    let V=list.flatMap(f=>f.xyz)
    for(let test of cert){
       let {n}=info[test.j]
       test.clearance=test.lo-Math.max(...V.map(p=>dot(n,sub(p.map(Math.fround),C))))
       assert(test.clearance>.00159)
    }
    let t=list.flatMap(f=>f.xyz),scale=t.map((p,j)=>Math.hypot(...sub(p,C).slice(0,2))/Math.hypot(...sub((keep?a.arr:sides)[Math.floor(j/3)].xyz[j%3],C).slice(0,2)))
    let range=[Math.min(...scale),Math.max(...scale)]
    let meta={first:a.first,lo:l,hi:h,c:C,cert,range,after:limits(t.flat())}
    checks.push(meta)
    draw.push(...list)
 }
 return {out:draw,checks}
}
// Emit convex horizontal sections, preserving outward winding on the podium and fins.
// Index each group independently for the far atlas. Seed IDs reference the original LOD2.
function pieces121(){
 let out=[],stats={},at=0
 function count(tag){stats[tag]=out.length-at;at=out.length}
 function face(X,N,section,seed){
   let q=X.map(p=>p.map(x=>Math.round(x*1e6)/1e6))
   let n=cross(sub(q[1],q[0]),sub(q[2],q[0]))
   assert(Math.abs(dot(n,N))>.000001,'piece normal '+section)
   if(dot(n,N)<0)q.reverse()
   for(let j=2;j<q.length;j++)out.push({xyz:[q[0],q[j-1],q[j]],uv:[[0,0],[1,0],[1,1]],section,seed})
 }
 function polygon(P,z,Z,part,seed,skip=[]){
   let L=P.map(p=>[...p,z]),U=P.map(p=>[...p,Z]),c=mul(P.reduce((a,b)=>add(a,b),[0,0]),1/P.length)
   if(!skip.includes('bottom'))face(L,[0,0,-1],part,seed)
   if(!skip.includes('top'))face(U,[0,0,1],part,seed)
   for(let j=0;j<P.length;j++){
      if(skip.includes(j))continue
      let k=(j+1)%P.length,p=sub(mul(add(P[j],P[k]),.5),c)
      face([L[j],L[k],U[k],U[j]],[...p,0],part,seed)
   }
 }
 function box(x,y,z,X,Y,Z,part,seed,skip=[]){polygon([[x,y],[X,y],[X,Y],[x,Y]],z,Z,part,seed,skip)}
 return {out,stats,count,face,polygon,box}
}

function urFar121(m,M){
 let terrace=urTerrace121(m,2)
 let {out,stats,count,polygon,box,face}=pieces121(),G=groupFaces(m),mid=groupFaces(M),find=(row,id)=>row.find(g=>g.first===id)
 let [base0,base1]=bbox(find(mid,793)),[sl0,sl1]=bbox(find(mid,361)),[p,q]=bbox(find(mid,349)),fins=[],posts=[]
 // Keep the source auditorium including its inset penthouse, podium and rooftop plant.
 for(let g of G){
    if([113,193,22].includes(g.first))continue
    for(let f of g.arr){
       if((g.first===34||g.first===46)&&f.n[2]<-.999999)continue
       if(terrace.M.has(f.f)){
           for(let q of terrace.M.get(f.f))out.push({xyz:q.xyz,uv:q.uv,seed:f.f,section:'parent'+g.first})
       }else out.push({xyz:f.xyz,uv:f.uv,seed:f.f,section:'parent'+g.first})
    }
 }
 // Keep the measured deck boundaries; use continuous slabs below the blind rooftop boxes.
 let roof=out.slice(32,54),lid=out.slice(149,172),rear=out.slice(174,176)
 const level=(A,z)=>A.every(f=>f.xyz.every(p=>Math.abs(p[2]-z)<.0001))
 assert(level(roof,14.3)&&level(lid,8.58)&&level(out.slice(94,111),-.10)&&rear.every(f=>f.xyz.every(p=>Math.abs(p[1]-5.396)<.00001)),'deck limits')
 let faceFor=lid[0].seed
 const low=out.slice(94,111).map(f=>({xyz:f.xyz.map(([x,y])=>[x,y,lid[0].xyz[0][2]]).reverse(),section:'parent58',seed:faceFor}))
 // The south wall of the upper step is entirely inside the podium.
 out.splice(174,2)
 out.splice(149,23,...low)
 let points=roof.flatMap(f=>f.xyz)
 let pick=(x,y)=>{let p=points.find(q=>Math.abs(q[0]-x)<.00001&&Math.abs(q[1]-y)<.00001);assert(p,'deck vertex');return p}
 let Q=[[-24.2,-40.5],[24.2,-40.5],[24.2,-34.15],[34.3,-34.15],[34.3,6.83],[20.5762,6.83],[20.5762,5.3984],[-20.7394,5.3984],[-20.7394,6.83],[-34.3,6.83],[-34.3,-34.15],[-24.2,-34.15]].map(p=>pick(...p))
 let deck=[]
 for(let loop of [[0,1,2,11],[2,3,4,6],[6,4,5],[7,8,9],[10,11,7,9],[11,2,6,7]]){
    for(let k=2;k<loop.length;k++){
       let xyz=[loop[0],loop[k-1],loop[k]].map(i=>Q[i])
       assert(cross(sub(xyz[1],xyz[0]),sub(xyz[2],xyz[0]))[2]>0,'podium winding')
       deck.push({xyz,section:'parent0',seed:roof[0].seed})
    }
 }
 out.splice(32,22,...deck)
 count('podium')
 // Slightly flare the cap in the last 12 cm to approximate the two stepped profiles.
 const ring=([x,y],[X,Y],z)=>[[x,y,z],[X,y,z],[X,Y,z],[x,Y,z]]
 let bottom=ring(p,q,p[2]),wall=ring(p,q,q[2]),cap=ring(sl0,sl1,36.68)
 face(cap,[0,0,1],'cap',22)
 for(let [i,v]of [[0,[0,-1,0]],[1,[1,0,0]],[2,[0,1,0]],[3,[-1,0,0]]]){
    let next=(i+1)%4
    for(let [a,b,k]of [[bottom,wall,'shaft'],[wall,cap,'rim']])face([a[i],a[next],b[next],b[i]],v,k,26+i*2)
 }
 count('tower')
 // The 55 mm front return is visible beyond the current F wall.
 box(base0[0],base0[1],0,base1[0],-40.5,base1[2],'landing',6,[2])
 count('landing')
 for(let id=385;id<=781;id+=12){
    let g=find(mid,id),[a,b]=bbox(g),outer=id<589?a[1]:b[1],rear=id<589?-25.55:-7.6,side=id<589?-1:1
    assert(g.arr.length===12&&Math.abs(b[0]-a[0]-.3362)<.00011&&Math.abs(outer-rear)>.597,JSON.stringify([id,a,b,outer,rear,g.arr.length]))
    const end=[385,577,589,781].includes(id)
    let A=a[0],B=b[0],D=rear-side*.003,C=rear-side*.6
    let P=[[A,outer],[B,outer],...end?[[B,D],[A,D]]:[[(A+B)*.5,C]]]
    polygon(P,14.296,b[2],'rib'+id,side===1?30:26,end?['bottom',2]:['bottom'])
    fins.push({id,end,A,B,outer,side,rear,start:a[2],top:b[2]})
 }
 count('fins')
 for(let [i,id]of [[0,113],[1,193]]){
    let [a,b]=bbox(find(mid,i?4177:4045)),x=(a[0]+b[0])*.5,y=(a[1]+b[1])*.5
    const tag='post'+id
    function quad(dx,dy,z){return [[x+dx,y,z],[x,y+dy,z],[x-dx,y,z],[x,y-dy,z]]}
    function tri(dx,dy,z){return [[x+dx,y,z],[x-dx*.71,y+dy,z],[x-dx*.71,y-dy,z]]}
    let P=[quad(.3525,.156925,0),tri(.141,.06277,.395),tri(.1175,.05231,2.528),quad(.299,.139,2.607),quad(.3525,.156925,3.002)]
    face(P[0],[0,0,-1],tag,id)
    for(let k=0;k<4;k++)face([P[4][k],P[4][(k+1)%4],[x,y,3.16]],[0,0,1],tag,id+62)
    for(let j=0;j<4;j++){
       let l=P[j],h=P[j+1]
       let u=0,v=0
       while(u<l.length||v<h.length){
          let t=[l[u%l.length],h[v%h.length]]
          if((u+1)*h.length<=(v+1)*l.length)t.push(l[(++u)%l.length])
          else t.push(h[(++v)%h.length])
          let normal=mul(t.reduce((s,p)=>add(s,p),[0,0,0]),1/3)
          face(t,[normal[0]-x,normal[1]-y,0],tag,id+j*10)
       }
    }
    posts.push({x,y,lo:a,hi:b})
 }
 count('posts')
 assert(out.length<=500&&fins.length===34,'count '+out.length)
 return {out,stats,posts,fins,terrace:terrace.info}
}
function charts99(out){
 const faces=planes(surfaces15(out.map(f=>({...f,part:f.section})))),charts=[]
 for(let f of faces){
    let g=charts.find(h=>h.part===f.part&&dot(h.n,f.n)>.9999999&&Math.abs(dot(h.n,f.xyz[0])-h.c)<.00006)
    if(!g){
       let n=f.n,x=Math.abs(n[2])>.9999999?[1,0,0]:unit([-n[1],n[0],0])
       if(Math.abs(dot(x,n))>1e-10)x=unit(sub(x,mul(n,dot(x,n))))
       let y=unit(cross(n,x))
       let priority=n[2]<-.84?.28:n[2]>.98?.72:n[2]>.18?.85:/^(post|turret)/.test(f.part)?.72:/^steps|^porch$|^dormer/.test(f.part)?1.4:1
       if(f.part==='tower')priority=1.22
       if(f.part.startsWith('door'))priority=2.2
       if(f.part.startsWith('post50'))priority=1.7
       if(f.part.startsWith('steps'))priority=1.18
       if(f.part==='plinth')priority=.12
       if(/^leaf/.test(f.part))priority=2.5
       if(/^arch|^bar/.test(f.part))priority=1.32
       if(/^finial/.test(f.part))priority=1.2
       g={x,y,n,c:f.w,part:f.part,priority,f:[],ids:[]}
       charts.push(g)
    }
    g.f.push(f);g.ids.push(f.f)
 }
 for(let g of charts){
   let pts=g.f.flatMap(f=>f.xyz.map(p=>[dot(p,g.x),dot(p,g.y)]))
   let [l,h]=limits(pts.flat(),2)
   g.l=l;g.extent=sub(h,l);g.area=g.f.reduce((p,f)=>p+f.area,0)
   assert(Math.min(...g.extent)>.001,'length '+g.part)
 }
 return charts
}
function fit99(charts,density,size=1024,border=6){
 let items=charts.map((g,i)=>{
    let [w,h]=g.extent.map(d=>Math.max(6,Math.ceil(d*density*g.priority))+border*2)
    return {i,w,h}
 }).sort((a,b)=>Math.max(b.w,b.h)-Math.max(a.w,a.h)||b.w*b.h-a.w*a.h)
 let choices=[[0,0,size,size]]
 let placed=[]
 for(let t of items){
   let best=null
   for(let [x,y,w,h] of choices)for(let flip of [false,true]){
     let [u,v]=flip?[t.h,t.w]:[t.w,t.h]
     if(u>w||v>h)continue
     let score=(Math.min(w-u,h-v))*10000+Math.max(w-u,h-v)
     if(!best||score<best.score)best={id:t.i,x,y,w:u,h:v,flip,score}
   }
   if(!best)return null
   let {x:a,y:b,w:c,h:d}=best
   let newFree=[]
   for(let [x,y,w,h]of choices){
     if(x>=a+c||x+w<=a||y>=b+d||y+h<=b){newFree.push([x,y,w,h]);continue}
     if(x<a)newFree.push([x,y,a-x,h])
     if(x+w>a+c)newFree.push([a+c,y,w+x-a-c,h])
     if(y<b)newFree.push([x,y,w,b-y])
     if(y+h>b+d)newFree.push([x,b+d,w,h+y-b-d])
   }
   choices=newFree.filter(([x,y,w,h],i)=>w>=6&&h>=6&&!newFree.some(([a,b,c,d],j)=>i!==j&&x>=a&&y>=b&&x+w<=a+c&&y+h<=b+d&&(c*d>w*h||j<i)))
   placed.push(best)
 }
 return placed
}
function unwrap99(far,density=15,size=1024,border=6){
 const charts=charts99(far.out),positions=fit99(charts,density,size,border)
 assert(positions,'atlas full')
 let mapped=far.out.map(f=>({...f,uv:null}))
 let used=0
 for(let pos of positions){
    let {id,x,y,w,h,flip}=pos,c=charts[id],W=w-2*border,H=h-2*border
    c.pos=pos
    for(let f of c.f){
       mapped[f.f].uv=f.xyz.map(p=>{
          let s=(dot(p,c.x)-c.l[0])/c.extent[0],t=(dot(p,c.y)-c.l[1])/c.extent[1]
          return [(x+border+(flip?1-t:s)*W)/size,1-(y+border+(flip?1-s:1-t)*H)/size]
       })
    }
    used+=w*h
 }
 return {out:mapped,charts,density,size,used,border}
}
function nearest65(p,F){
 let best=null
 for(let q of F){
   let [a,b,c]=q.P,D=ar(q.P),x=ar([a,p,c])/D,y=ar([a,b,p])/D
   if(x>=-1e-10&&y>=-1e-10&&x+y<=1.0000000001)return {q,u:x,v:y,d:0}
   for(let [i,k] of [[0,1],[1,2],[2,0]]){
     let l=q.P[i],r=q.P[k],u=sub(r,l),t=Math.max(0,Math.min(1,dot(u,sub(p,l))/dot(u,u)))
     let d=Math.hypot(...sub(p,plus(l,u,t)))
     if(!best||d<best.d){
       let z=[0,0,0];z[i]=1-t;z[k]=t
       best={q,u:z[1],v:z[2],d}
     }
   }
 }
 return best
}
function axes67(f){
 let a=sub(f.xyz[1],f.xyz[0]),b=sub(f.xyz[2],f.xyz[0]),c=sub(f.uv[1],f.uv[0]),d=sub(f.uv[2],f.uv[0]),det=c[0]*d[1]-c[1]*d[0]
 let U=unit(mul(sub(mul(a,d[1]),mul(b,c[1])),1/det)),V=mul(unit(cross(f.n,U)),Math.sign(det))
 return [U,V,f.n]
}
function orient67(src,dst){
 let [X,Y,N]=axes67(src),[x,y,n]=axes67(dst)
 let v=cross(N,n),c=dot(N,n)
 if(c<-.99)return [1,0,0,1]
 let rot=q=>add(q,add(cross(v,q),mul(cross(v,cross(v,q)),1/(1+c))))
 let U=rot(X),V=rot(Y)
 return [dot(x,U),dot(x,V),dot(y,U),dot(y,V)]
}


function relay119(w,v,plan){
 let Q=planes(v),groups=new Map(groupFaces(w).map(g=>[g.first,g.arr])),stats={count:0,missing:0,maxUV:0,centres:0,maxCentreUV:0,maxDepth:0}
 for(let a of plan.info){
    if(!a.faces)continue
    let L=groups.get(a.id),axis=L[0].n
    for(let j=a.start;j<a.start+a.faces;j++){
       const q=Q[j]
       for(let k=0;k<4;k++){
         let p=plus(k===3?rayBlend32(q.xyz,1/3,1/3):q.xyz[k],axis,-a.dx)
         let val=k===3?rayBlend32(q.uv,1/3,1/3):q.uv[k],best=Infinity,depth=Infinity
         for(let f of L){
            let [o,r,s]=f.xyz,u=sub(r,o),v=sub(s,o),h=sub(p,o),n=unit(cross(u,v)),d=dot(cross(u,v),n)
            let tx=dot(cross(h,v),n)/d,ty=dot(cross(u,h),n)/d
            if(tx<-.0005||ty<-.0005||tx+ty>1.0005)continue
            let projected=f.uv[0].map((z,i)=>z+tx*(f.uv[1][i]-z)+ty*(f.uv[2][i]-z))
            let error=Math.hypot(...sub(val,projected))
            if(error<best){best=error;depth=Math.abs(dot(h,n))}
         }
         if(!isFinite(best)){stats.missing++;continue}
         if(k===3){stats.centres++;stats.maxCentreUV=Math.max(stats.maxCentreUV,best)}
         else{stats.count++;stats.maxUV=Math.max(stats.maxUV,best)}
         stats.maxDepth=Math.max(stats.maxDepth,depth)
       }
    }
 }
 return stats
}
function back119(m,w,info,limit=.035){
 let F=planes(w),id=[]
 for(let g of info)for(let j=0;j<g.faces;j++)id[g.start+j]=g.id
 let T=scene32(m),backs={}
 for(let f of F)for(let [a,b]of [[.51,.41],[.01,.02],[.05,.94],[.928,.054],[.333,.34]]){
     let p=rayBlend32(f.xyz,a,b),g=T.intersect(p,mul(f.n,-1),Math.max(.25,limit+.001))
     let h=backs[id[f.f]]??={n:0,far:0,flat:0,l:1,h:0,eg:null}
     h.n++;if(g.i<0||g.d>limit){h.far++;h.eg=nd(p,4)}
     if(g.d<.001)h.flat++
     if(g.i>=0){h.l=Math.min(h.l,g.d);h.h=Math.max(h.h,g.d)}
 }
 let counts=Object.values(backs).reduce((s,q)=>[s[0]+q.n,s[1]+q.far,s[2]+q.flat,Math.min(s[3],q.l),Math.max(s[4],q.h)],[0,0,0,1,0])
 return {backs,counts}
}
function countEdges120(m){
 let E=new Map(),step=m.p.length/3
 for(let i=0;i<m.t.length;i+=3)for(let j=0;j<3;j++){
    let a=m.t[i+j],b=m.t[i+(j+1)%3],k=Math.min(a,b)*step+Math.max(a,b)
    E.set(k,(E.get(k)||0)+(a>b?1000:1))
 }
 let out=[E.size,0,0,0]
 for(let v of E.values()){
    let q=v%1000+Math.floor(v/1000)
    if(q===1)out[1]++;else if(q>2)out[2]++;else if(v!==1001)out[3]++
 }
 return out
}
// Compact snapshot of the existing georeferenced shell and six dated stations.
function urSource121(){return {"orthos":{"curved_north_flat":{"polygon_2024_ortho_pixels":[[566,155],[615,145],[649,171],[648,193],[622,208],[572,190]],"train":{"n":3465,"p10_50_90_navd88_m":[55.02,55.06,55.1]},"hold":{"n":752,"p10_50_90_navd88_m":[55,55.03,55.06]}},"low_rectangular_front":{"polygon_2024_ortho_pixels":[[452,367],[488,384],[476,414],[434,394]],"train":{"n":1140,"p10_50_90_navd88_m":[60.71,60.74,60.77]},"hold":{"n":532,"p10_50_90_navd88_m":[60.68,60.7,60.72]}},"low_rectangular_east":{"polygon_2024_ortho_pixels":[[641,378],[661,342],[662,368],[648,397],[632,412]],"train":{"n":508,"p10_50_90_navd88_m":[60.72,60.74,60.77]},"hold":{"n":354,"p10_50_90_navd88_m":[60.67,60.7,60.72]}},"low_rectangular_rear_mixed_edges":{"polygon_2024_ortho_pixels":[[449,205],[491,226],[478,243],[442,230]],"train":{"n":1215,"p10_50_90_navd88_m":[60.74,60.76,61.666]},"hold":{"n":360,"p10_50_90_navd88_m":[60.7,60.72,61.57]}},"east_step_mixed":{"polygon_2024_ortho_pixels":[[518,407],[529,413],[523,426],[509,421]],"train":{"n":178,"p10_50_90_navd88_m":[61.084,61.525,61.886]},"hold":{"n":78,"p10_50_90_navd88_m":[61.077,61.545,61.863]}},"west_apparent_fan_mixed":{"polygon_2024_ortho_pixels":[[465,279],[471,271],[484,278],[483,290],[473,294],[465,286]],"train":{"n":279,"p10_50_90_navd88_m":[90.17,91.71,92.86]},"hold":{"n":151,"p10_50_90_navd88_m":[91.65,91.76,92.86]}},"east_apparent_fan_mixed":{"polygon_2024_ortho_pixels":[[586,351],[597,351],[605,358],[602,368],[591,369],[585,362]],"train":{"n":246,"p10_50_90_navd88_m":[90.94,92.91,93.03]},"hold":{"n":150,"p10_50_90_navd88_m":[90.25,92.85,92.991]}},"front_plaza_ground":{"polygon_2024_ortho_pixels":[[444,453],[460,459],[458,468],[440,462]],"train":{"n":143,"p10_50_90_navd88_m":[46.46,46.48,46.5]},"hold":{"n":69,"p10_50_90_navd88_m":[46.43,46.44,46.47]}},"upper_station_west_83m":{"polygon_epsg6347_m":[[587586.95,4518076.03],[587588.17,4518075.44],[587587.37,4518073.82],[587586.15,4518074.41]],"train":{"n":40,"p10_50_90_navd88_m":[83.119,83.14,83.17]},"hold":{"n":21,"p10_50_90_navd88_m":[83.07,83.1,83.11]}},"upper_station_mid_83m":{"polygon_epsg6347_m":[[587603.56,4518065.23],[587606,4518064.05],[587605.4,4518062.83],[587602.96,4518064.01]],"train":{"n":51,"p10_50_90_navd88_m":[83.15,83.17,83.2]},"hold":{"n":29,"p10_50_90_navd88_m":[83.12,83.13,83.142]}},"upper_east_cap_85m":{"polygon_epsg6347_m":[[587629.29,4518062.29],[587630.51,4518061.7],[587629.42,4518059.47],[587628.2,4518060.06]],"train":{"n":46,"p10_50_90_navd88_m":[85.52,85.55,85.57]},"hold":{"n":34,"p10_50_90_navd88_m":[85.5,85.52,85.53]}}},"evidence":{"sha":"b0e7f16ab4ff645a3a109099a3c7644bccfa20b9","path":"candidates/20261120-uris-north-roof-control/evidence.json"},"mesh":"# Derived 2014 CityGML Uris massing; only matched primary roof heights fitted to 2017.\n# No geometry details in intentionally historic or unverified portions; z=0 is provisional NAVD88 46.46.\no Uris_Survey_Envelope\nv 3.57255 25.53555 8.58000\nv 2.32742 25.62502 8.58000\nv 2.23915 25.62472 8.58000\nv 6.04163 25.17041 8.58000\nv 4.81169 25.38383 8.58000\nv 4.56050 25.41455 8.58000\nv 7.25948 24.89577 8.58000\nv 6.89332 24.97837 8.58000\nv 8.46192 24.56057 8.58000\nv 9.23829 24.30179 8.58000\nv 10.80925 23.71215 8.58000\nv 9.64625 24.16578 8.58000\nv 11.62080 23.32331 8.58000\nv 13.06013 22.63349 8.58000\nv 14.04232 22.03544 8.58000\nv 16.52864 20.32591 8.58000\nv 15.19193 21.33552 8.58000\nv 18.12052 19.00619 8.58000\nv 17.18363 19.83120 8.58000\nv 19.10746 18.03597 8.58000\nv 19.01505 18.13540 8.58000\nv 20.66800 16.26530 8.58000\nv 19.86488 17.22101 8.58000\nv 21.87607 14.56868 8.58000\nv 21.42237 15.27064 8.58000\nv 23.37433 12.07806 8.58000\nv 22.77717 13.17439 8.58000\nv 24.40065 9.80291 8.58000\nv 23.91594 10.95341 8.58000\nv 20.99522 -13.12124 8.58000\nv 25.19456 7.43663 8.58000\nv 24.82724 8.62975 8.58000\nv 25.33536 6.88216 8.58000\nv 25.74830 5.00292 8.58000\nv 25.50190 6.22672 8.58000\nv 26.05629 2.52602 8.58000\nv 25.93325 3.76832 8.58000\nv 26.05119 -1.21596 8.58000\nv 26.11535 0.03078 8.58000\nv 25.92489 -2.45791 8.58000\nv 25.17640 -6.12419 8.58000\nv 25.48693 -4.91513 8.58000\nv 24.80579 -7.31623 8.58000\nv 23.34363 -10.76081 8.58000\nv 23.88829 -9.63746 8.58000\nv 21.31216 -14.50720 8.58000\nv 18.13762 -18.39091 8.58000\nv 18.95207 -18.85940 8.58000\nv 19.25640 -18.29806 8.58000\nv -20.73257 12.67416 8.58000\nv -22.06013 10.22599 8.58000\nv -19.89298 14.10350 8.58000\nv -20.53733 13.03430 8.58000\nv -18.44814 16.13881 8.58000\nv -19.19606 15.13921 8.58000\nv -16.80739 18.01959 8.58000\nv -17.65129 17.09968 8.58000\nv -9.73937 23.11263 8.58000\nv -14.98690 19.72716 8.58000\nv -15.91850 18.89612 8.58000\nv -13.30314 21.02776 8.58000\nv -14.01497 20.51056 8.58000\nv -11.95971 21.92678 8.58000\nv -13.00508 21.24431 8.58000\nv -10.88165 22.55613 8.58000\nv -7.47768 24.11040 8.58000\nv -8.63775 23.64928 8.58000\nv -7.14834 24.22254 8.58000\nv -5.09575 24.85581 8.58000\nv -6.29606 24.51289 8.58000\nv -4.76341 24.93298 8.58000\nv -2.65118 25.35968 8.58000\nv -3.87976 25.13832 8.58000\nv -2.41338 25.39039 8.58000\nv -1.41299 25.51937 8.58000\nv -0.08192 25.61724 8.58000\nv -0.16850 25.61695 8.58000\nv 26.11701 1.27910 8.58000\nv 25.73661 -3.69197 8.58000\nv 24.37606 -8.48836 8.58000\nv 15.37021 -16.79916 11.17000\nv 18.13762 -18.39091 11.17000\nv 20.99522 -13.12124 11.17000\nv -21.68068 1.54627 11.17000\nv 14.63868 -18.14839 11.17000\nv -20.97333 2.85073 11.17000\nv -22.06013 10.22599 11.17000\nv -24.92889 4.93560 11.17000\nv 18.13762 -18.39091 14.30000\nv 15.37021 -16.79916 14.30000\nv 14.63868 -18.14839 14.30000\nv 26.24607 -25.54790 14.30000\nv 27.39140 -23.43573 14.30000\nv 18.95207 -18.85940 14.30000\nv 23.32189 -30.94050 14.30000\nv 24.78897 -28.23500 14.30000\nv 3.43498 -47.27756 14.30000\nv 14.25177 -47.66685 14.30000\nv 7.55238 -39.68477 14.30000\nv 12.69979 -50.52888 14.30000\nv 11.14644 -53.39343 14.30000\nv -1.54743 -54.04451 14.30000\nv 9.59182 -56.26029 14.30000\nv 7.98912 -59.21588 14.30000\nv 8.03926 -59.12343 14.30000\nv 7.38020 -58.88571 14.30000\nv -3.02681 -58.56493 14.30000\nv -1.69318 -56.10559 14.30000\nv -2.44425 -55.69835 14.30000\nv -26.70570 -47.93650 14.30000\nv -3.95359 -60.27410 14.30000\nv -8.47588 -50.53189 14.30000\nv -2.27496 -55.38610 14.30000\nv -4.39459 -52.74520 14.30000\nv -5.20321 -44.49687 14.30000\nv -44.36272 -32.70506 14.30000\nv -46.73309 -37.07638 14.30000\nv -43.72282 -33.05208 14.30000\nv -41.08007 -33.02313 14.30000\nv -43.05561 -31.82166 14.30000\nv -37.96211 -27.27311 14.30000\nv -40.16330 -23.63568 14.30000\nv -36.04600 -16.04280 14.30000\nv -45.06567 -13.11570 14.30000\nv -52.44751 -26.72872 14.30000\nv -24.92889 4.93560 14.30000\nv -32.92558 9.27194 14.30000\nv -34.44750 6.46534 14.30000\nv -21.68068 1.54627 14.30000\nv -20.97333 2.85073 14.30000\nv 15.80404 -44.80411 14.30000\nv -36.95572 -35.25965 14.30000\nv -33.83777 -29.50953 14.30000\nv -31.60767 -7.85489 14.30000\nv 11.99201 -31.49744 14.30000\nv 17.35612 -41.94208 14.30000\nv 21.84922 -33.65616 14.30000\nv 18.87745 -39.13648 14.30000\nv -12.43034 -18.25402 14.30000\nv -1.12192 -46.71008 14.30000\nv -7.05314 -21.16988 14.30000\nv 20.36745 -36.38872 14.30000\nv -8.47588 -50.53189 16.35000\nv -4.39459 -52.74520 16.35000\nv -1.12192 -46.71008 16.35000\nv -5.20321 -44.49687 16.35000\nv -41.08007 -33.02313 16.34000\nv -36.95572 -35.25965 16.34000\nv -33.83777 -29.50953 16.34000\nv -37.96211 -27.27311 16.34000\nv -40.16330 -23.63568 36.68000\nv 3.43498 -47.27756 36.68000\nv -36.04600 -16.04280 36.68000\nv 7.55238 -39.68477 36.68000\nv 11.99201 -31.49744 38.82278\nv -7.05314 -21.16988 38.82278\nv -10.79384 -28.06823 38.82278\nv -12.43034 -18.25402 38.82278\nv -31.60767 -7.85489 38.82278\nv -16.17105 -25.15238 38.82278\nv 7.55238 -39.68477 38.82278\nv -36.04600 -16.04280 38.82278\nv -16.17105 -25.15238 41.71940\nv -10.79384 -28.06823 41.71940\nv -7.05314 -21.16988 41.71940\nv -12.43034 -18.25402 41.71940\nv 25.33536 6.88216 -8.46380\nv 25.74830 5.00292 -8.46380\nv 25.93325 3.76832 -8.46380\nv 26.05629 2.52602 -8.46380\nv 26.11701 1.27910 -8.46380\nv 26.11535 0.03078 -8.46380\nv 26.05119 -1.21596 -8.46380\nv 21.87607 14.56868 -8.46380\nv 25.92489 -2.45791 -8.46380\nv 25.73661 -3.69197 -8.46380\nv 25.48693 -4.91513 -8.46380\nv 25.17640 -6.12419 -8.46380\nv 24.37606 -8.48836 -8.46380\nv 23.88829 -9.63746 -8.46380\nv 23.34363 -10.76081 -8.46380\nv -24.92889 4.93560 -8.46380\nv 21.31216 -14.50720 -8.46380\nv 19.25640 -18.29806 -8.46380\nv 18.95207 -18.85940 -8.46380\nv 27.39140 -23.43573 -8.46380\nv 26.24607 -25.54790 -8.46380\nv 24.78897 -28.23500 -8.46380\nv 23.32189 -30.94050 -8.46380\nv -1.54743 -54.04451 -8.46380\nv 17.35612 -41.94208 -8.46380\nv 15.80404 -44.80411 -8.46380\nv 14.25177 -47.66685 -8.46380\nv 12.69979 -50.52888 -8.46380\nv 11.14644 -53.39343 -8.46380\nv 9.59182 -56.26029 -8.46380\nv 7.38020 -58.88571 -8.46380\nv 8.03926 -59.12343 -8.46380\nv 7.98912 -59.21588 -8.46380\nv -2.44425 -55.69835 -8.46380\nv -1.69318 -56.10559 -8.46380\nv -3.02681 -58.56493 -8.46380\nv -3.95359 -60.27410 -8.46380\nv -26.70570 -47.93650 -8.46380\nv -43.72282 -33.05208 -8.46380\nv -46.73309 -37.07638 -8.46380\nv -44.36272 -32.70506 -8.46380\nv -43.05561 -31.82166 -8.46380\nv -52.44751 -26.72872 -8.46380\nv -45.06567 -13.11570 -8.46380\nv -34.44750 6.46534 -8.46380\nv -32.92558 9.27194 -8.46380\nv -19.19606 15.13921 -8.46380\nv -20.73257 12.67416 -8.46380\nv -19.89298 14.10350 -8.46380\nv -20.53733 13.03430 -8.46380\nv -18.44814 16.13881 -8.46380\nv -9.73937 23.11263 -8.46380\nv -17.65129 17.09968 -8.46380\nv -16.80739 18.01959 -8.46380\nv -13.30314 21.02776 -8.46380\nv -15.91850 18.89612 -8.46380\nv -14.98690 19.72716 -8.46380\nv -14.01497 20.51056 -8.46380\nv -13.00508 21.24431 -8.46380\nv -11.95971 21.92678 -8.46380\nv -10.88165 22.55613 -8.46380\nv -7.14834 24.22254 -8.46380\nv -8.63775 23.64928 -8.46380\nv -7.47768 24.11040 -8.46380\nv -4.76341 24.93298 -8.46380\nv -6.29606 24.51289 -8.46380\nv -5.09575 24.85581 -8.46380\nv -2.41338 25.39039 -8.46380\nv -3.87976 25.13832 -8.46380\nv -2.65118 25.35968 -8.46380\nv -0.08192 25.61724 -8.46380\nv -1.41299 25.51937 -8.46380\nv -0.16850 25.61695 -8.46380\nv 2.23915 25.62472 -8.46380\nv 2.32742 25.62502 -8.46380\nv 3.57255 25.53555 -8.46380\nv 4.56050 25.41455 -8.46380\nv 4.81169 25.38383 -8.46380\nv 6.04163 25.17041 -8.46380\nv 8.46192 24.56057 -8.46380\nv 6.89332 24.97837 -8.46380\nv 7.25948 24.89577 -8.46380\nv 9.23829 24.30179 -8.46380\nv 11.62080 23.32331 -8.46380\nv 9.64625 24.16578 -8.46380\nv 10.80925 23.71215 -8.46380\nv 14.04232 22.03544 -8.46380\nv 13.06013 22.63349 -8.46380\nv 15.19193 21.33552 -8.46380\nv 16.52864 20.32591 -8.46380\nv 17.18363 19.83120 -8.46380\nv 18.12052 19.00619 -8.46380\nv 19.01505 18.13540 -8.46380\nv 19.10746 18.03597 -8.46380\nv 19.86488 17.22101 -8.46380\nv 20.66800 16.26530 -8.46380\nv 21.42237 15.27064 -8.46380\nv 22.77717 13.17439 -8.46380\nv 23.37433 12.07806 -8.46380\nv 23.91594 10.95341 -8.46380\nv 24.40065 9.80291 -8.46380\nv 24.82724 8.62975 -8.46380\nv 25.19456 7.43663 -8.46380\nv 25.50190 6.22672 -8.46380\nv 24.80579 -7.31623 -8.46380\nv -22.06013 10.22599 -8.46380\nv 21.84922 -33.65616 -8.46380\nv 18.87745 -39.13648 -8.46380\nv 20.36745 -36.38872 -8.46380\nv -2.27496 -55.38610 -8.46380\nv 18.40910 -18.54707 10.48667\nv -34.56656 -13.31350 22.47426\nv -8.84554 -20.19793 32.57960\nv -10.63794 -19.22597 23.43980\nv 9.03226 -36.95566 30.64852\nv -23.01638 8.46253 -1.91920\nv -27.59445 6.38105 -0.87587\nv 21.76518 -20.38484 6.71207\nf 1 2 3\nf 4 5 6\nf 7 8 9\nf 10 9 8\nf 11 12 13\nf 14 13 15\nf 16 17 15\nf 18 19 16\nf 20 21 18\nf 22 23 24\nf 24 25 22\nf 26 27 24\nf 28 29 30\nf 31 32 33\nf 34 35 33\nf 36 37 30\nf 38 39 30\nf 40 38 30\nf 41 42 30\nf 43 41 30\nf 44 45 30\nf 46 44 30\nf 47 48 49\nf 50 51 30\nf 52 53 50\nf 54 55 50\nf 56 57 58\nf 59 60 61\nf 61 62 59\nf 63 64 61\nf 58 65 63\nf 66 67 68\nf 69 70 71\nf 72 73 74\nf 75 74 76\nf 76 77 75\nf 1 3 6\nf 4 6 8\nf 10 8 13\nf 10 13 12\nf 24 16 30\nf 20 18 16\nf 20 24 23\nf 26 24 29\nf 33 32 30\nf 37 34 30\nf 39 78 30\nf 79 30 42\nf 80 30 45\nf 47 49 46\nf 52 50 55\nf 57 54 30\nf 61 60 58\nf 58 63 61\nf 58 68 67\nf 68 71 70\nf 71 74 73\nf 3 76 30\nf 8 6 13\nf 15 30 16\nf 24 20 16\nf 28 30 32\nf 78 36 30\nf 43 30 80\nf 30 47 46\nf 50 30 54\nf 56 58 60\nf 71 68 58\nf 74 30 76\nf 13 30 15\nf 6 30 13\nf 79 40 30\nf 30 58 57\nf 71 58 74\nf 24 30 29\nf 33 30 34\nf 58 30 74\nf 30 6 3\nf 81 82 83\nf 84 85 86\nf 87 88 86\nf 81 83 86\nf 81 86 85\nf 87 86 83\nf 89 90 91\nf 92 93 94\nf 95 96 94\nf 97 98 99\nf 100 97 101\nf 102 103 97\nf 104 105 106\nf 102 106 103\nf 107 108 109\nf 110 111 112\nf 113 114 109\nf 110 112 115\nf 116 117 118\nf 119 120 118\nf 119 121 120\nf 122 123 124\nf 122 120 121\nf 124 125 122\nf 126 127 128\nf 129 130 126\nf 94 89 91\nf 92 94 96\nf 131 99 98\nf 101 97 103\nf 105 103 106\nf 112 111 114\nf 118 117 119\nf 132 119 117\nf 122 121 133\nf 120 122 125\nf 129 126 134\nf 95 94 135\nf 136 99 131\nf 98 97 100\nf 107 114 111\nf 110 132 117\nf 97 122 115\nf 134 124 123\nf 128 134 126\nf 137 95 135\nf 138 99 136\nf 109 114 107\nf 132 110 133\nf 124 134 128\nf 91 135 94\nf 102 114 113\nf 115 133 110\nf 129 134 139\nf 140 114 102\nf 133 115 122\nf 129 139 141\nf 97 115 140\nf 129 141 91\nf 97 140 102\nf 135 91 141\nf 99 138 135\nf 137 135 142\nf 142 135 138\nf 143 144 145\nf 145 146 143\nf 147 148 149\nf 149 150 147\nf 151 152 153\nf 154 153 152\nf 155 156 157\nf 158 159 160\nf 161 155 157\nf 162 160 159\nf 161 157 160\nf 160 162 161\nf 163 164 165\nf 165 166 163\nf 167 168 169\nf 167 170 171\nf 167 172 173\nf 174 175 176\nf 174 177 178\nf 174 179 180\nf 174 180 181\nf 182 183 184\nf 185 186 187\nf 185 188 189\nf 190 191 192\nf 190 193 194\nf 190 195 196\nf 197 198 199\nf 196 197 190\nf 200 201 202\nf 200 203 204\nf 205 206 207\nf 208 209 210\nf 211 212 182\nf 213 214 215\nf 214 216 215\nf 214 213 217\nf 218 219 220\nf 221 222 223\nf 223 224 221\nf 221 225 226\nf 226 227 218\nf 228 229 230\nf 231 232 233\nf 234 235 236\nf 237 234 238\nf 238 239 237\nf 240 241 242\nf 243 244 245\nf 246 247 248\nf 247 246 249\nf 250 251 252\nf 253 250 254\nf 253 255 256\nf 256 257 258\nf 258 259 260\nf 174 261 262\nf 262 263 174\nf 174 264 265\nf 174 266 267\nf 167 268 269\nf 168 167 270\nf 172 167 171\nf 174 176 177\nf 174 271 179\nf 188 185 187\nf 185 191 190\nf 190 194 195\nf 197 196 198\nf 203 200 202\nf 206 205 204\nf 182 210 211\nf 217 218 214\nf 218 217 219\nf 218 222 221\nf 221 226 218\nf 229 228 218\nf 232 231 228\nf 235 234 231\nf 218 237 240\nf 240 242 243\nf 247 243 245\nf 251 250 249\nf 218 174 181\nf 260 256 258\nf 261 174 260\nf 266 174 265\nf 167 267 268\nf 170 167 169\nf 175 167 173\nf 272 181 183\nf 185 189 273\nf 274 185 275\nf 193 190 192\nf 276 200 204\nf 204 205 208\nf 210 182 208\nf 250 218 240\nf 222 218 220\nf 218 228 231\nf 218 234 237\nf 250 243 247\nf 247 249 250\nf 260 174 256\nf 267 167 174\nf 174 178 271\nf 182 184 185\nf 275 185 273\nf 190 276 204\nf 204 208 182\nf 218 181 214\nf 234 218 231\nf 250 240 243\nf 174 253 256\nf 175 174 167\nf 191 185 274\nf 185 204 182\nf 181 272 214\nf 174 218 253\nf 204 185 190\nf 183 182 272\nf 253 218 250\nf 87 83 30\nf 30 51 87\nf 83 82 47\nf 47 30 83\nf 89 94 48\nf 277 48 47\nf 277 47 82\nf 277 82 89\nf 277 89 48\nf 126 130 86\nf 86 88 126\nf 130 129 84\nf 84 86 130\nf 129 91 85\nf 85 84 129\nf 91 90 81\nf 81 85 91\nf 90 89 82\nf 82 81 90\nf 149 148 132\nf 132 133 149\nf 148 147 119\nf 119 132 148\nf 147 150 121\nf 121 119 147\nf 150 149 133\nf 133 121 150\nf 144 114 145\nf 140 145 114\nf 144 143 112\nf 112 114 144\nf 143 146 115\nf 115 112 143\nf 146 145 140\nf 140 115 146\nf 162 159 134\nf 278 134 123\nf 278 123 153\nf 278 153 162\nf 278 162 134\nf 158 139 159\nf 134 159 139\nf 279 166 165\nf 279 165 156\nf 279 156 141\nf 279 141 166\nf 280 141 139\nf 280 139 158\nf 280 158 166\nf 280 166 141\nf 156 155 135\nf 135 141 156\nf 281 155 161\nf 281 161 154\nf 281 154 99\nf 281 99 155\nf 99 135 155\nf 154 152 97\nf 97 99 154\nf 152 151 122\nf 122 97 152\nf 151 153 123\nf 123 122 151\nf 165 164 157\nf 157 156 165\nf 164 163 160\nf 160 157 164\nf 166 158 163\nf 160 163 158\nf 161 162 153\nf 153 154 161\nf 35 167 33\nf 167 35 270\nf 33 269 31\nf 269 33 167\nf 268 32 31\nf 31 269 268\nf 267 28 32\nf 32 268 267\nf 266 29 28\nf 28 267 266\nf 265 26 29\nf 29 266 265\nf 264 27 26\nf 26 265 264\nf 174 24 27\nf 27 264 174\nf 263 25 24\nf 24 174 263\nf 25 262 22\nf 262 25 263\nf 261 23 22\nf 22 262 261\nf 23 260 20\nf 260 23 261\nf 259 21 20\nf 20 260 259\nf 258 18 21\nf 21 259 258\nf 18 257 19\nf 257 18 258\nf 19 256 16\nf 256 19 257\nf 255 17 16\nf 16 256 255\nf 253 15 17\nf 17 255 253\nf 15 254 14\nf 254 15 253\nf 250 13 14\nf 14 254 250\nf 252 11 13\nf 13 250 252\nf 11 251 12\nf 251 11 252\nf 249 10 12\nf 12 251 249\nf 246 9 10\nf 10 249 246\nf 248 7 9\nf 9 246 248\nf 247 8 7\nf 7 248 247\nf 245 4 8\nf 8 247 245\nf 244 5 4\nf 4 245 244\nf 243 6 5\nf 5 244 243\nf 242 1 6\nf 6 243 242\nf 241 2 1\nf 1 242 241\nf 240 3 2\nf 2 241 240\nf 237 76 3\nf 3 240 237\nf 239 77 76\nf 76 237 239\nf 238 75 77\nf 77 239 238\nf 234 74 75\nf 75 238 234\nf 236 72 74\nf 74 234 236\nf 235 73 72\nf 72 236 235\nf 231 71 73\nf 73 235 231\nf 233 69 71\nf 71 231 233\nf 232 70 69\nf 69 233 232\nf 228 68 70\nf 70 232 228\nf 230 66 68\nf 68 228 230\nf 229 67 66\nf 66 230 229\nf 218 58 67\nf 67 229 218\nf 227 65 58\nf 58 218 227\nf 226 63 65\nf 65 227 226\nf 225 64 63\nf 63 226 225\nf 64 221 61\nf 221 64 225\nf 224 62 61\nf 61 221 224\nf 223 59 62\nf 62 224 223\nf 222 60 59\nf 59 223 222\nf 60 220 56\nf 220 60 222\nf 219 57 56\nf 56 220 219\nf 217 54 57\nf 57 219 217\nf 213 55 54\nf 54 217 213\nf 215 52 55\nf 55 213 215\nf 216 53 52\nf 52 215 216\nf 214 50 53\nf 53 216 214\nf 272 51 50\nf 50 214 272\nf 182 88 87\nf 282 87 51\nf 282 51 272\nf 282 272 182\nf 282 182 87\nf 126 212 127\nf 283 212 126\nf 283 126 88\nf 283 88 182\nf 283 182 212\nf 211 128 127\nf 127 212 211\nf 210 124 128\nf 128 211 210\nf 209 125 124\nf 124 210 209\nf 208 120 125\nf 125 209 208\nf 120 205 118\nf 205 120 208\nf 207 116 118\nf 118 205 207\nf 206 117 116\nf 116 207 206\nf 204 110 117\nf 117 206 204\nf 203 111 110\nf 110 204 203\nf 111 202 107\nf 202 111 203\nf 201 108 107\nf 107 202 201\nf 200 109 108\nf 108 201 200\nf 276 113 109\nf 109 200 276\nf 190 102 113\nf 113 276 190\nf 197 106 102\nf 102 190 197\nf 199 104 106\nf 106 197 199\nf 198 105 104\nf 104 199 198\nf 196 103 105\nf 105 198 196\nf 195 101 103\nf 103 196 195\nf 194 100 101\nf 101 195 194\nf 193 98 100\nf 100 194 193\nf 192 131 98\nf 98 193 192\nf 191 136 131\nf 131 192 191\nf 274 138 136\nf 136 191 274\nf 138 275 142\nf 275 138 274\nf 273 137 142\nf 142 275 273\nf 137 189 95\nf 189 137 273\nf 188 96 95\nf 95 189 188\nf 187 92 96\nf 96 188 187\nf 186 93 92\nf 92 187 186\nf 284 185 48\nf 284 48 94\nf 284 94 93\nf 284 93 185\nf 93 186 185\nf 184 49 48\nf 48 185 184\nf 183 46 49\nf 49 184 183\nf 46 181 44\nf 181 46 183\nf 180 45 44\nf 44 181 180\nf 45 179 80\nf 179 45 180\nf 271 43 80\nf 80 179 271\nf 178 41 43\nf 43 271 178\nf 177 42 41\nf 41 178 177\nf 42 176 79\nf 176 42 177\nf 175 40 79\nf 79 176 175\nf 40 173 38\nf 173 40 175\nf 172 39 38\nf 38 173 172\nf 171 78 39\nf 39 172 171\nf 170 36 78\nf 78 171 170\nf 169 37 36\nf 36 170 169\nf 168 34 37\nf 37 169 168\nf 34 270 35\nf 270 34 168\n","axes":{"width_depth_m":[68.61447529864617,80.9921077286683],"local_east_north_rotation":[[0.8790707809481951,0.47669126495367026],[-0.47669126495367026,0.8790707809481951]],"asset_axis_central_offset_m":[0.9434635522222905,-14.373964244291606],"current_6x9_dimensions_m":[48,72],"min_integer_8m_cells_math_only":[9,11],"no_scaling_or_reflection":true,"placement_note":"Mathematical bbox only. No existing plop settings, building origin, lot meaning, roads or usable frontage were changed; reserve margins and verify in CS2."},"tiers":{"54.76471":{"action":"fit primary matched stable height only","calibrated_navd88_m":55.03999999999999,"comparison_historical_minus_observation_not_absolute_survey_error":-0.27528999999999115,"train_in_band_n":16709,"hold_in_band_n":3581,"train_inside_all_z_n":18336,"hold_inside_all_z_n":3923,"hold_abs_vertical_p50_p90_p95_m":[0.030000000000001137,0.06999999999999318,0.0800000000000125]},"56.71145":{"action":"fit primary matched stable height only","calibrated_navd88_m":57.629999999999995,"comparison_historical_minus_observation_not_absolute_survey_error":-0.9185499999999962,"train_in_band_n":5527,"hold_in_band_n":2089,"train_inside_all_z_n":5579,"hold_inside_all_z_n":2124,"hold_abs_vertical_p50_p90_p95_m":[0.05000000000001137,0.0800000000000125,0.09999999999999432]},"60.30248":{"action":"fit primary matched stable height only","calibrated_navd88_m":60.75999999999999,"comparison_historical_minus_observation_not_absolute_survey_error":-0.45751999999998816,"train_in_band_n":20653,"hold_in_band_n":10286,"train_inside_all_z_n":34133,"hold_inside_all_z_n":14031,"hold_abs_vertical_p50_p90_p95_m":[0.03999999999999204,0.06999999999999318,0.09000000000000341]},"62.98827":{"action":"fit primary matched stable height only","calibrated_navd88_m":62.81,"comparison_historical_minus_observation_not_absolute_survey_error":0.1782699999999977,"train_in_band_n":283,"hold_in_band_n":146,"train_inside_all_z_n":283,"hold_inside_all_z_n":146,"hold_abs_vertical_p50_p90_p95_m":[0.030000000000001137,0.0800000000000125,0.09000000000000341]},"63.00226":{"action":"fit primary matched stable height only","calibrated_navd88_m":62.79999999999998,"comparison_historical_minus_observation_not_absolute_survey_error":0.20226000000001676,"train_in_band_n":298,"hold_in_band_n":147,"train_inside_all_z_n":298,"hold_inside_all_z_n":147,"hold_abs_vertical_p50_p90_p95_m":[0.03999999999999204,0.06999999999999318,0.06999999999999318]},"82.71374":{"action":"fit primary matched stable height only","calibrated_navd88_m":83.13999999999999,"comparison_historical_minus_observation_not_absolute_survey_error":-0.426259999999985,"train_in_band_n":3479,"hold_in_band_n":1918,"train_inside_all_z_n":5696,"hold_inside_all_z_n":3138,"hold_abs_vertical_p50_p90_p95_m":[0.03999999999999204,0.08999999999997499,0.09999999999999432]},"85.28278":{"action":"retain historical tier; no one-to-one height correspondence","all_window_train_count":5325,"all_window_holdout_count":3297},"88.1794":{"action":"retain historical tier; no one-to-one height correspondence","all_window_train_count":513,"all_window_holdout_count":332}},"ground":{"crop_sha256":"daee0f76a703915143e90fb2c346e874069001e954126fd695d774e8bf9b194c","height_ref":"NAVD88 Geoid12B US survey feet","dem_bounds_EPSG2263_ft":[994600,233660,995300,234375],"ground_only":true,"station_labels":"Approximate visually selected flat pavement; not surveyed doorway sill or property low point","patches":{"front-west":{"ortho_center_px":[390,425],"state_plane_ft":[994863.5666126657,233942.608886572],"lonlat":[-73.96166011691093,40.80878784423139],"samples":81,"nine_ft_square_grid":true,"percentiles_ft":[152.1199951171875,152.1699981689453,152.22999572753906,152.3000030517578,152.3800048828125],"percentiles_m":[46.36626724425324,46.381508204910936,46.3997954973449,46.421133772443326,46.445518379318]},"front-central":{"ortho_center_px":[450,457],"state_plane_ft":[994908.1277027335,233918.95943438893],"lonlat":[-73.96149918437006,40.808722879395425],"samples":81,"nine_ft_square_grid":true,"percentiles_ft":[152.30999755859375,152.33999633789062,152.3800048828125,152.44000244140625,152.47999572753906],"percentiles_m":[46.42418010421958,46.433323750436564,46.445518379318,46.46380567175196,46.4759956497452]},"front-east":{"ortho_center_px":[516,488],"state_plane_ft":[994957.1436305556,233896.05166493903],"lonlat":[-73.96132215857507,40.80865994464997],"samples":81,"nine_ft_square_grid":true,"percentiles_ft":[152.13999938964844,152.19000244140625,152.27000427246094,152.36000061035156,152.94000244140625],"percentiles_m":[46.37236455869396,46.38760551935166,46.41199012622634,46.43942106487729,46.61620597655258]},"western-side":{"ortho_center_px":[322,263],"state_plane_ft":[994813.0236384644,234062.41076161835],"lonlat":[-73.96184250712396,40.8091167277372],"samples":81,"nine_ft_square_grid":true,"percentiles_ft":[151.64999389648438,151.6999969482422,151.75999450683594,151.85000610351562,151.9600067138672],"percentiles_m":[46.223010585669606,46.23825154632731,46.256538838761266,46.28397442830042,46.31750268139208]},"eastern-side":{"ortho_center_px":[658,443],"state_plane_ft":[995062.5656177163,233929.38299382094],"lonlat":[-73.96094128489494,40.80875130151898],"samples":81,"nine_ft_square_grid":true,"percentiles_ft":[156.5800018310547,156.61000061035156,156.6699981689453,156.77000427246094,156.82000732421875],"percentiles_m":[47.725680009465485,47.73482365568246,47.75311094811642,47.78359286943183,47.798833830089535]},"north-plaza":{"ortho_center_px":[463,50],"state_plane_ft":[994917.6479285514,234220.00196509337],"lonlat":[-73.96146431565285,40.80954914616247],"samples":81,"nine_ft_square_grid":true,"percentiles_ft":[154.33999633789062,155.25,155.6300048828125,155.80999755859375,155.8800048828125],"percentiles_m":[47.042924969638996,47.32029464058928,47.43612036052197,47.49098223782385,47.51232051292227]}}},"sources":[{"path":"candidates/20261120-uris-2017-grade-control/ground-samples.json","sha":"a7685a6ceccc0f301623b33c33635ce004eddbea"},{"path":"candidates/20261120-uris-survey-envelope/asset-axis-envelope-check.json","sha":"8c157848bb60f887a7710a3be6c3d172169f3522"},{"path":"candidates/20261120-uris-survey-envelope/calibrated-envelope.obj","sha":"927928a92eeac3fc3515fac39a30c470af727e4a"},{"path":"candidates/20261120-uris-survey-envelope/measurements.json","sha":"d655961bc70096274e877449df1309e4ea9dd3fa"}]}}
function urShell121(){
 const data=urSource121(),r=data.axes.local_east_north_rotation,c=data.axes.asset_axis_central_offset_m
 const V=[],F=[],tier=data.tiers,groups=[]
 for(let [h,q]of Object.entries(tier)){
   let nav=q.calibrated_navd88_m??Number(h),z=+((nav-46.46).toFixed(2))
   groups.push({id:+h,nav,z,fit:q.calibrated_navd88_m!=null,area:0,faces:[]})
 }
 for(let row of data.mesh.split('\n')){
    let [t,...v]=row.split(' '),[x,y,z]=v.map(Number)
    if(t==='v')V.push([x*r[0][0]+y*r[1][0]-c[0],x*r[0][1]+y*r[1][1]-c[1],z])
    if(t==='f'){
      let X=[V[x-1],V[y-1],V[z-1]],[a,b,h]=X,n=cross(sub(b,a),sub(h,a))
      if(n[2]>.000001&&a[2]>1&&Math.abs(n[2])>.99999*Math.hypot(...n)){
        let q=groups.find(v=>Math.abs(v.z-a[2])<.0051)
        assert(q,'unexpected height '+a[2]);q.area+=n[2]*.5;q.faces.push(F.length)
      }
      F.push({xyz:X,uv:[[0,0],[1,0],[1,1]]})
    }
 }
 assert(V.length===284&&F.length===564)
 let stations=Object.entries(data.ground.patches).map(([k,q])=>[k,q.percentiles_m[2],q.percentiles_m[2]-46.46])
 for(let g of groups)g.box=limits(g.faces.flatMap(i=>F[i].xyz.flat()))
 return {shell:surfaces15(F),groups,stations,bounds:limits(V.flat())}
}
// Fit sixteen existing chords to the dated 73-point profile. Keep the
// two ends and surveyed summit stationary; no scaling of the hall axes.
function arc121(){
 let R=urShell121(),F=planes(R.shell),V=new Map
 for(let i of R.groups[0].faces)for(let v of F[i].xyz)if(v[1]>16)V.set(v.slice(0,2).join(),v.slice(0,2))
 let P=[...V.values()].sort((a,b)=>b[0]-a[0])
 assert(P.length===73)
 let crest=P.reduce((a,p,i)=>p[1]>P[a][1]?i:a,0)
 const station=(a,b)=>{
    let L=[0]
    for(let i=a+1;i<=b;i++)L.push(L.at(-1)+Math.hypot(...sub(P[i],P[i-1])))
    return Array.from({length:721},(_,i)=>{
       if(!i)return P[a]
       if(i===720)return P[b]
       let d=L.at(-1)*i/720,j=L.findIndex(x=>x>=d)
       return plus(P[a+j-1],sub(P[a+j],P[a+j-1]),(d-L[j-1])/(L[j]-L[j-1]))
    })
 }
 let X=station(0,crest).slice(0,-1).concat(station(crest,P.length-1))
 let base=Array.from({length:17},(_,i)=>X[i*90])
 let Q=base.slice(),c=mul(add(P[0],P[72]),.5)
 const proj=(p,a,b)=>{
    let s=sub(b,a),t=Math.min(1,Math.max(0,((p[0]-a[0])*s[0]+(p[1]-a[1])*s[1])/(s[0]*s[0]+s[1]*s[1])))
    return Math.hypot(...sub(p,plus(a,s,t)))
 }
 function samples(P){
    let out=[]
    for(let i=0;i<P.length-1;i++)for(let j=0;j<20;j++)out.push(plus(P[i],sub(P[i+1],P[i]),j/20))
    return out.concat([P.at(-1)])
 }

 // Deterministic minimax fit with a small RMS tie break, at millimetre increments.
 let offsets=new Array(17).fill(0)
 for(let pass of [.01,.002,.001])for(let loop=0;loop<2;loop++)for(let k of [1,7,2,6,3,5,4,15,9,14,10,13,11,12]){
    let score=1e9,best
    let A=Q[k-1],B=Q[k+1],D=sub(base[k],c),N=mul(D,1/Math.hypot(...D))
    let m=offsets[k],r=pass===.01?12:4
    for(let j=-r;j<=r;j++){
        let h=m+pass*j
        if(Math.abs(h)>.13)continue
        let q=plus(base[k],N,h),max=0,sum=0,loss=0
        for(let i=(k-1)*90;i<=(k+1)*90;i++){
            let p=X[i],e=Math.min(proj(p,A,q),proj(p,q,B))
            max=Math.max(max,e);sum+=e*e
        }
        loss=.45*max+.55*Math.sqrt(sum/181)
        if(loss<score){score=loss;best={q,h}}
    }
    offsets[k]=best.h;Q[k]=best.q
 }
 function check(A,B){
    let dist=[]
    for(let p of samples(A)){
       let d=Infinity
       for(let j=1;j<B.length;j++)d=Math.min(d,proj(p,B[j-1],B[j]))
       dist.push(d)
    }
    return {n:dist.length,range:quant(dist,[0,.5,.95,1],6),rms:Math.sqrt(dist.reduce((s,v)=>s+v*v,0)/dist.length)}
 }
 let old=Array.from({length:17},(_,i)=>[-.25+24.96*Math.cos(i*Math.PI/16),14.35+26.15*Math.sin(i*Math.PI/16)])
 return {P,Q,old,offsets,check,error:check(P,Q),reverse:check(Q,P),unfit:check(P,base)}
}
function urArc121(m){
 let {P,Q,old,offsets,check,unfit}=arc121(),C=new Map,M=new Map,different=0,minDot=1
 for(let f of planes(m))for(let [x,y,z]of f.xyz)if(y>13)C.set(x.toFixed(3)+','+y.toFixed(3),[x,y])
 const V=[...C.values()].sort((a,b)=>b[0]-a[0])
 assert(V.length===17&&V.every((p,i)=>Math.hypot(...sub(p,old[i]))<.002),'auditorium arc '+V.length)
 let K=new Map(V.map((v,i)=>[v.map(a=>a.toFixed(3)).join(','),Q[i]]))
 for(let f of planes(m)){
   if(!f.xyz.some(p=>p[1]>13||Math.abs(p[1]-6.63)<.0002))continue
   let q=face33(m,f)
   q.xyz=q.xyz.map(([x,y,z])=>{
      let h=y>13?K.get(x.toFixed(3)+','+y.toFixed(3)):null
      if(h)return [...h,z]
      if(Math.abs(y-6.63)<.0002&&Math.abs(x)>24)return [x>0?Q[0][0]:Q.at(-1)[0],y,z]
      return [x,y,z]
   })
   let [a,b,c]=q.xyz,h=cross(sub(b,a),sub(c,a)),d=dot(unit(h),f.n)
   assert(d>.965&&Math.hypot(...h)>1.e-8,'arc '+f.f+' '+d)
   minDot=Math.min(minDot,d);different++
   q.seed=f.f;q.origin_index=f.f;q.section='curved'
   delete q.orig;delete q.nrm
   M.set(f.f,[q])
 }
 return {M,info:{vertices:Q,offsets,unfit,different,minDot,sourceToOld:check(P,V),sourceToNew:check(P,Q),newToSource:check(Q,P)}}
}
// Match the 2014 footprint of the inset terrace and the two low plant rooms.
// Keep the historic upper equipment approximate. Interpolate charts in situ.
function urTerrace121(m,t){
 const far=t===2,F=planes(m),M=new Map,top=[5682,4698,286][t]
 // Use explicit provenance keys for the roof and wall, then independently check normals.
 const low=t===2?14:113,high=t===2?15:116
 const x0=-20.7394,x1=20.5762,y=5.3984,z=9.58
 const R=F[top],[a,b,c]=R.xyz
 assert(a[0]<-34&&c[0]>34&&b[1]<-27&&R.n[2]>.99999,'roof '+top)
 const D=[x1,c[1],c[2]],E=[x1,y,c[2]],J=[x0,y,a[2]],K=[x0,a[1],a[2]]
 const uv=(p,f)=>{
    let [l,m,n]=f.xyz.map(q=>q.slice(0,2)),w=p.slice(0,2),det=ar([l,m,n]),r=ar([l,w,n])/det,s=ar([l,m,w])/det
    assert(Math.min(r,s,1-r-s)>-.00001,'roof UV')
    return rayBlend32(f.uv,r,s)
 }
 const at=p=>p[1]<-27&&p[1]>-35&&p[2]>14.29&&Math.abs(p[0])>15&&Math.abs(p[0])<22
 const newCorner=([x,v,Z])=>{
    let left=x<0
    return [left?(x<-19?-21.314:-16.6223):(x<18?15.6938:20.3366),v<-30?(left?-34.2382:-34.0876):(left?-27.6972:-27.2223),Z]
 }
 const moved=p=>at(p)?newCorner(p):p
 const P=[a,b,c,D,E,J,K]
 let triangles=[[0,1,5],[0,5,6],[1,4,5],[1,2,4],[2,3,4]].map(ids=>({xyz:ids.map(k=>moved(P[k])),v:ids.map(k=>k<3?R.v[k]:null),uv:ids.map(k=>uv(P[k],R)),section:'podRoof',origin_index:top,seed:top}))
 M.set(top,triangles)
 let pts=[[a[0],a[1]],[x0,a[1]],[x0,y],[x1,y],[x1,c[1]],[c[0],c[1]]]
 
 const emit=(f,h,A,B,l,H,tag)=>{
    // Source corners in order: right bottom, left bottom, left top and right top.
    const S=f.uv.concat([h.uv[2]]),[[R,,z0],[L,,z1],[,,Z0]]=f.xyz
    assert(f.n[1]>.99999&&R>34&&L<-34&&Z0-z0>.2&&Math.abs(z1-z0)<1.e-4,'wall orientation '+f.f)
    const value=(s,v)=>{
       let u=s[0],d=R-u
       // Reuse the full swatch for narrow returns and the two-texel fascia.
       if(A[0]===B[0]||Math.abs(S[0][0]-S[1][0])<.001)d=s===A?R-L:0
       let w=(v-z0)/(Z0-z0),x=d/(R-L)
       return plus(plus(S[0],sub(S[1],S[0]),x),sub(plus(S[3],sub(S[2],S[3]),x),plus(S[0],sub(S[1],S[0]),x)),w)
    }
    let Q=[B,A,A,B],Z=[l,l,H,H]
    return [[0,1,2],[0,2,3]].map(ids=>({xyz:ids.map(i=>[...Q[i],Z[i]]),uv:ids.map(i=>value(Q[i],Z[i])),origin_index:f.f,section:tag,seed:f.f}))
 }
 let walls=[]
 for(let i=low;i<=high;i+=2){
    let f=F[i],h=F[i+1],l=f.xyz[0][2],Z=f.xyz[2][2]
    if(far)walls.push(...emit(f,h,pts[0],pts.at(-1),l,z,'backs'))
    for(let j=0;j<5;j++)walls.push(...emit(f,h,pts[j],pts[j+1],far?z:l,Z,'backs'))
 }
 M.set(low,walls);for(let i=low+1;i<=high;i++)M.set(i,[])
 let adjust=0,step=0
 for(let f of F){
    if(M.has(f.f))continue
    let q=face33(m,f),affect=false
    if(q.xyz.some(at)){
       assert(q.xyz.filter(at).every(p=>Math.min(...[-21.31,-16.63,15.7,20.33].map(x=>Math.abs(x-p[0])))<.001),'plant vertex '+f.f)
       q.xyz=q.xyz.map(moved);affect=true;adjust++
    }
    let upper=f.xyz.every(p=>p[2]>8.57)&&f.xyz.some(p=>p[2]>11.16&&p[2]<11.18&&p[1]>6.9&&p[1]<12.86)
    if(upper&&q.xyz.some(p=>Math.abs(p[1]-6.94)<.001)){
       q.xyz=q.xyz.map(([x,v,Z])=>[x,Math.abs(v-6.94)<.001?5.396:v,Z])
       affect=true;step++
    }
    if(affect){
       let [p,r,s]=q.xyz
       assert(dot(unit(cross(sub(r,p),sub(s,p))),f.n)>.99998,'shoulder '+f.f)
       delete q.orig;delete q.nrm;q.origin_index=f.f;q.seed=f.f;q.section='annex'+(+upper)
       M.set(f.f,[q])
    }
 }
 assert(step===8&&adjust>20,'terrace '+step+'/'+adjust)
 let arc=urArc121(m)
 for(let [id,list]of arc.M){assert(!M.has(id));M.set(id,list)}
 let fascia=urLip121(m,t,M)
 return {M,info:{fascia,arc:arc.info,x0,x1,y,step,adjust,extra:walls.length-(high-low+1)+4}}
}
function urLip121(m,t,M){
 if(t===2)return null
 let F=planes(m),entry=F[59],Y=entry.xyz[2][1],Z=entry.xyz[2][2]
 assert(entry.n[1]<-.99999&&Math.abs(Y+40.47)<.00001&&Math.abs(Z-14.3)<.00001)
 const i=t===0?1045:829
 let G=groupFaces(m).find(g=>g.first===i),[l,h]=bbox(G)
 assert(l[1]===-40.5&&h[1]===-33.65&&Math.abs(h[2]-14.536)<.0001)
 let height=(Z-l[2])/(h[2]-l[2])
 let changes=0,tiny=0
 for(let f of G.arr){
    if(f.n[1]>.99999||f.n[2]<-.99999){M.set(f.f,[]);continue}
    let q=face33(m,f),top=f.n[2]>.99999
    q.xyz=f.xyz.map(([x,y,z])=>[x,y>-40?Y:y,z>14?Z:z])
    let u=limits(f.uv.flat(),2)
    q.uv=f.uv.map(([a,b],k)=>{
       let s=f.xyz[k]
       if(top){
          // Sample at least two texels across the 30 mm return to keep half UV distinct.
          let base=u[0][0]
          if(s[1]>-40){tiny++;return [base+2/4096,b]}
          return [a,b]
       }
       let edge=f.uv.find((v,j)=>f.xyz[j][2]<14)
       assert(edge)
       a=edge[0]+height*(a-edge[0])
       if(Math.abs(f.n[0])>.99999){
          let at=f.uv.find((v,j)=>f.xyz[j][1]<-40)
          assert(at)
          if(s[1]>-40){tiny++;b=at[1]+Math.sign(b-at[1])*2/4096}
       }
       return [a,b]
    })
    let [x,y,z]=q.xyz
    assert(dot(unit(cross(sub(y,x),sub(z,x))),f.n)>.99999)
    delete q.orig;delete q.nrm
    q.origin_index=f.f
    q.section='frontRim';M.set(f.f,[q]);changes++
 }
 return {i,height,Y,Z,changes,tiny}
}
function place121(){
 const s=urSource121(),R=s.axes.local_east_north_rotation,b=s.axes.asset_axis_central_offset_m
 function xy([u,v]){
    const a=6378137,T=20037508.342789244,k=.29858214173896974,f=1/298.257222101,e=2*f-f*f,d=e/(1-e)
    const lon=((u+154428*256)*k-T)/a,lat=Math.atan(Math.sinh((T-(v+196936*256)*k)/a))
    const L=Math.cos(lat)*(lon+75*Math.PI/180),q=Math.tan(lat)**2,c=d*Math.cos(lat)**2,N=a/Math.sqrt(1-e*Math.sin(lat)**2)
    const M=a*((1-e/4-3*e*e/64-5*e**3/256)*lat-(3*e/8+3*e**2/32+45*e**3/1024)*Math.sin(2*lat)+(15*e**2/256+45*e**3/1024)*Math.sin(4*lat)-35*e**3/3072*Math.sin(6*lat))
    const x=500000+.9996*N*(L+(1-q+c)*L**3/6+(5-18*q+q*q+72*c-58*d)*L**5/120)
    const y=.9996*(M+N*Math.tan(lat)*(L*L/2+(5-q+9*c+4*c*c)*L**4/24+(61-58*q+q*q+600*c-330*d)*L**6/720))
    return [x,y]
 }
 function local(p){
    let A=sub(xy(p),[587623.1421979353,4518097.006500896])
    return [A[0]*R[0][0]+A[1]*R[1][0]-b[0],A[0]*R[0][1]+A[1]*R[1][1]-b[1]]
 }
 return {proj:xy([590,218]),stations:Object.entries(s.orthos||{}).filter(([k,v])=>v.polygon_2024_ortho_pixels).map(([k,v])=>({key:k,polygon:v.polygon_2024_ortho_pixels.map(local),hold:v.hold,train:v.train}))}
}
function urStation121(models){
 let A=place121(),m=models.map(t=>scene32(t)),G=A.stations.filter(t=>['low_rectangular_front','low_rectangular_east','curved_north_flat'].includes(t.key))
 let result=[]
 for(let {key,polygon:P,train,hold}of G){
    const ground=46.46,ds=[],med=hold.p10_50_90_navd88_m[1],goal=key==='curved_north_flat'?8.58:14.30
    let [[a,b],[c,d]]=limits(P.flat(),2)
    let inside=(x,y)=>{
       let q=false
       for(let j=0;j<P.length;j++){
          let [u,v]=P[j],[r,s]=P[(j+1)%P.length]
          if((v>y)!==(s>y)&&x<u+(y-v)*(r-u)/(s-v))q=!q
       }
       return q
    }
    for(let i=0;i<113;i++)for(let j=0;j<97;j++){
       let x=a+(c-a)*(i+.464)/113,y=b+(d-b)*(j+.382)/97
       if(inside(x,y))ds.push([x,y,45])
    }
    let rows=m.map(S=>{
       let n=0,over=0,hit=0,miss=0,clear=0,H=[]
       for(let p of ds){
          n++
          let h=S.intersect(p,[0,0,-1],45.4)
          if(h.i<0){miss++;continue}
          let z=45-h.d;H.push(z)
          if(z-goal>.20)over++
          if(Math.abs(z-goal)<.0101)hit++
          if(Math.abs(z+ground-med)<.10)clear++
       }
       return {n,over,hit,miss,clear,range:quant(H,[0,.1,.5,.9,1],5)}
    })
    result.push({key,goal,train,hold,rows})
 }
 let d=Math.hypot(...sub(A.proj,[587623.1421979353,4518097.006500896]))
 assert(d<.001,'origin projection')
 return {origin_m:d,...A,result}
}
function urControl121(list,step=.147,offset=[.2751,.5537]){
 let {shell,groups,stations,bounds}=urShell121(),R=scene32(shell),M=list.map(m=>scene32(m)),own=[]
 groups.forEach((q,k)=>q.faces.forEach(f=>own[f]=k))
 const stats=groups.map(q=>list.map(m=>({n:0,good:0,missing:0,below:0,above:0,near:0,above1:0,below1:0,z:[],plan:[],err:[],bad:null})))
 for(let i=0;i*step<=68.7;i++)for(let j=0;j*step<=81.1;j++){
    let x=(i+offset[0])*step-34.35,y=(j+offset[1])*step-40.55,D=[0,0,-1],p=[x,y,45],f=R.intersect(p,D,44)
    if(f.i<0||own[f.i]==null)continue
    let k=own[f.i],z=45-f.d
    for(let l=0;l<M.length;l++){
        let a=stats[k][l],g=M[l].intersect(p,D,45.25);a.n++
        if(g.i<0){a.missing++;continue}
        let actual=45-g.d,e=actual-z
        a.z.push(actual);a.err.push(e)
        if(Math.abs(e)<.0101)a.good++
        if(Math.abs(e)<.10)a.near++
        if(e<-.10)a.below++
        if(e>.10)a.above++
        if(e<-1)a.below1++
        if(e>1)a.above1++
        if(Math.abs(e)>.10){
           a.plan.push(x,y)
           if(!a.bad||Math.abs(e)>Math.abs(a.bad.e))a.bad={x,y,z,actual,e,face:g.i}
        }
    }
 }
 return {step,offset,stations,bounds,tiers:groups.map(({faces,...g},k)=>({...g,stats:stats[k].map(({z,plan,err,...a})=>({...a,heightRange:z.length?quant(z,[0,.05,.50,.95,1],5):null,err:err.length?quant(err,[0,.05,.5,.95,1],5):null,outside:plan.length?limits(plan,2):null}))}))}
}
function urBake121(entry,old,far,a,texture,ss=2){
 const O=planes(old),F=planes(far),S=scene32(entry),T=scene32(old),K=a.size,G=new Map(groupFaces(old).map(v=>[v.first,v.arr]))
 const tags=['MaskMap','ControlMask','Emissive','BaseColor','Normal'],near={},prior={},result={},stats={lowAlphaPrior:0,palette:{},direct:0,backup:0,template:0,active:0,edge:0,unused:0,sourceRange:[1,0],parts:{}}
 let linear=Float64Array.from({length:256},(_,i)=>i<=10?i/(255*12.92):((i/255+.055)/1.055)**2.4)
 const encode=x=>x<=.0031308?x*3294.6:255*(1.055*Math.pow(x,1/2.4)-.055)
 for(let tag of tags){
    let c=['MaskMap','ControlMask','Emissive'].includes(tag)?4:3,v=near[tag]=texture(tag,false,true),p=prior[tag]=texture(tag,false,false)
    assert(v.c===c&&p.c===c&&v.W===4096&&v.H===4096&&p.W===1024&&p.H===1024)
    // Exact byte palette for the three repeated maps, retaining all channels.
    if(c===4){
       let dict=new Map,old=v.colors,table=[],ids=new Uint16Array(v.W*v.H)
       for(let i=0,j=0;i<ids.length;i++,j+=c){
          let code=old[j]+256*old[j+1]+65536*old[j+2]+(c===4?16777216*old[j+3]:0)
          let id=dict.get(code)
          if(id===undefined){
             id=dict.size;assert(id<65536,'palette capacity')
             dict.set(code,id);for(let k=0;k<c;k++)table.push(old[j+k])
          }
          ids[i]=id
       }
       stats.palette[tag]=dict.size
       // Do not mutate cached input maps.
       near[tag]=v={c,W:v.W,H:v.H,colors:Uint8Array.from(table),ids}
    }
    let im=result[tag]=new Uint8Array(K*K*c)
    if(tag==='Normal'||tag==='MaskMap'){
        im.set(tag==='Normal'?[128,128,255]:[0,0,0,90])
        for(let k=c;k<im.length;k*=2)im.copyWithin(k,0,k)
    }
 }
 function deposit(img,uv,tar,index,gamma){
    let {c,W,H,colors}=img,x=uv[0]*W-.5,y=(1-uv[1])*H-.5,X=Math.floor(x),Y=Math.floor(y),u=x-X,v=y-Y,i0=(X+W)%W,i1=(X+1+W)%W,j0=(Y+H)%H*W,j1=(Y+1+H)%H*W
    let A=(i0+j0)*c,B=(i1+j0)*c,C=(i0+j1)*c,D=(i1+j1)*c
    if(img.ids){let id=img.ids;A=id[i0+j0]*c;B=id[i1+j0]*c;C=id[i0+j1]*c;D=id[i1+j1]*c}
    for(let k=0;k<c;k++){
       let a=colors[A+k],b=colors[B+k],r=colors[C+k],s=colors[D+k]
       if(gamma&&k<3){
         a=linear[a];b=linear[b]
         r=linear[r];s=linear[s]
       }
       tar[k+index]+=(1-v)*((1-u)*a+u*b)+v*((1-u)*r+u*s)
    }
 }
 function backup(g,f){
    let id=a.out[f.f].seed
    assert(id!==undefined,'missing template');return O[id]
 }
 for(let g of a.charts){
    let {x,y,w,h}=g.pos,polys=g.f.map(f=>({f:F[f.f],P:F[f.f].uv.map(([u,v])=>[u*K,(1-v)*K]),fallback:backup(g,f)}))
    const n=g.n,dir=mul(n,-1),cache=new Map(),r=stats.parts[g.part]??=[0,0,0]
    let small=/^post/.test(g.part),reach=small?.2:/^rib/.test(g.part)?.14:g.part==='shaft'?.17:.29,depth=small?.31:/^rib/.test(g.part)?.28:.48
    for(let y0=y;y0<y+h;y0++)for(let x0=x;x0<x+w;x0++){
       let center=nearest65([x0+.5,y0+.5],polys)
       if(center.d>a.border+.66){stats.unused++;continue}
       let ratio=center.d>.83?1:ss,den=ratio*ratio
       if(ratio===1)stats.edge++;else stats.active++
       let accum=[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],N=[0,0,0]
       for(let i=0;i<ratio;i++)for(let j=0;j<ratio;j++){
          let q=ratio===1?center:nearest65([x0+(i+.5)/ratio,y0+(j+.5)/ratio],polys)
          let f=q.q.f,p=rayBlend32(f.xyz,q.u,q.v)
          let origin=plus(p,n,reach),ray=S.intersect(origin,dir,reach+depth,face=>dot(face.n,n)>.52)
          let src,uv,im
          if(ray.i>=0){
             src=ray.f;uv=rayBlend32(src.uv,ray.u,ray.v);im=near
             stats.direct++;r[0]++
             stats.sourceRange[0]=Math.min(stats.sourceRange[0],ray.d-reach);stats.sourceRange[1]=Math.max(stats.sourceRange[1],ray.d-reach)
          }else{
             im=prior;let v=T.intersect(origin,dir,reach+depth,face=>dot(face.n,n)>.52)
             let ok=v.i>=0
             if(ok){
                src=v.f;uv=rayBlend32(src.uv,v.u,v.v)
                ok=sample52(prior.BaseColor,uv[0],uv[1],3)>254.9999
                if(!ok)stats.lowAlphaPrior++
             }
             if(ok){stats.backup++;r[1]++}
             else{src=q.q.fallback;uv=rayBlend32(src.uv,1/3,1/3);stats.template++;r[2]++}
          }
          deposit(im.BaseColor,uv,accum,0,true);deposit(im.MaskMap,uv,accum,4,false)
          deposit(im.Emissive,uv,accum,8,false);deposit(im.ControlMask,uv,accum,12,false)
          let nn=[0,0,0];deposit(im.Normal,uv,nn,0,false)
          let code=1e6*f.f+(im===near?0:500000)+src.f
          if(!cache.has(code))cache.set(code,orient67(src,f))
          let e=cache.get(code),dx=nn[0]-128,dy=nn[1]-128
          N[0]+=e[0]*dx+e[1]*dy;N[1]+=e[2]*dx+e[3]*dy;N[2]+=nn[2]-128
       }
       let offset=y0*K+x0,norm=unit(N),col=v=>Math.max(0,Math.min(255,Math.round(v)))
       for(let k=0;k<3;k++){
         result.BaseColor[3*offset+k]=col(encode(accum[k]/den))
         
         result.Normal[3*offset+k]=col(128+norm[k]*127)
       }
       for(let k=0;k<4;k++){result.Emissive[4*offset+k]=col(accum[8+k]/den);result.ControlMask[4*offset+k]=col(accum[12+k]/den)}
       for(let k=0;k<4;k++)result.MaskMap[4*offset+k]=col(accum[k+4]/den)
    }
 }
 assert(stats.direct+stats.backup+stats.template===stats.active*ss*ss+stats.edge)
 return {stats,result}
}

function urProbe121(m,far,lamp=null){
 const S=scene32(m),probe=(n)=>({n,hits:0,misses:0,match:0,range:[null,null],maxError:0}),take=(rec,p,d,t,max=2,tol=.0004)=>{
    let q=S.intersect(p,d,max)
    if(q.i===-1){rec.misses++;return}
    let v=max===0?0:q.d,e=Math.abs(q.d-t)
    if(!rec.hits)rec.range=[v,v]
    rec.hits++;rec.range=[Math.min(rec.range[0],v),Math.max(rec.range[1],v)]
    rec.maxError=Math.max(e,rec.maxError);if(e<tol)rec.match++
 }
 let ribs=[]
 for(let {id,A,B,outer,side,rear,top,start} of far.fins){
    let face=probe(7*29),crown=probe(7*9)
    for(let i=0;i<7;i++){
       let x=A+(B-A)*(i+.4327)/7
       for(let j=0;j<29;j++){
          let z=start+(top-start)*(j+.413)/29
          take(face,[x,outer+side*.187,z],[0,-side,0],.187,1.10)
       }
       for(let j=0;j<9;j++){
          let y=outer+(rear-outer)*(j+.573)/9
          take(crown,[x,y,top+.087],[0,0,-1],.087,1)
       }
    }
    ribs.push({id,face,crown})
 }
 let step=probe(431*6),topEdges=probe(431),grade=probe(431),cap=probe(241*2),body=probe(241*2)
 for(let i=0;i<431;i++){
    let x=-23.968+47.936*(i+.7763)/431
    for(let j=0;j<6;j++){
       let z=(j+.561)*.7/6
       take(step,[x,-40.564,z],[0,1,0],.009,.29)
    }
    take(topEdges,[x,-40.539,.774],[0,0,-1],.063,.14)
    take(grade,[x,-40.533,-.21],[0,0,1],.21,1)
 }
 for(let side of [-1,1]){
   for(let i=0;i<241;i++){
      let x=-24.95+49.53*(i+.642)/241
      let y=side<0?-25.5999:-7.5501
      take(cap,[x,y+side*.09,36.671],[0,-side,0],.09,.22,.0046)
      take(body,[x,(side<0?-25.55:-7.6)+side*.07,36.46],[0,-side,0],.07,.25)
   }
 }
 let fixtures=[]
 if(lamp){
    for(let g of groupFaces(lamp)){
       let [a,b]=limits(g.arr.flatMap(f=>f.xyz.flat()))
       let c=mul(add(a,b),.5),P=new Map
       for(let f of g.arr)for(let p of f.xyz)P.set(p.slice(0,2).join(','),p.slice(0,2))
       let floor=probe(3*P.size),lid=probe(3*P.size)
       for(let point of P.values())for(let ratio of [.15,.59,.997]){
          let xy=point.map((x,j)=>c[j]+ratio*(x-c[j]))
          take(floor,[...xy,a[2]+.002],[0,0,-1],.002,.05)
          take(lid,[...xy,b[2]-.002],[0,0,1],.002,.05)
       }
       fixtures.push({floor,lid})
    }
 }
 return {ribs,step,topEdges,grade,cap,body,fixtures}
}
function urProof121(get,t){
 let A=get(t),B=get(t,'',true),W=get(t,'_Win'),V=get(t,'_Win',true),far=urFar121(get(2),get(1))
 let body=t<2?urBody121(A):unwrap99(far,6.2,1024,6)
 let plan=t<2?urPanes121(A,W):urPanes121(get(1),get(1,'_Win'),W)
 verifyWriter(A,body.out,B);verifyWriter(W,plan.list,V)
 const vertex=recheck67(body.out,B),window=recheck67(plan.list,V)
 let luminaire=null,checks=null
 const checkMap=q=>Object.values(q).every(v=>!v.intersections&&!v.zeros&&!v.inv&&!v.small)
 if(t<2){
    let a=get(t,'_Gls'),b=get(t,'_Gls',true),glass=urLamp121(A,a,true)
    verifyWriter(a,glass.out,b)
    let matches=recheck67(glass.out,b),orig=planes(a),fin=planes(b)
    let clearances=glass.checks.flatMap(k=>k.cert.map(q=>q.clearance))
    let dotMin=Math.min(...orig.map((q,i)=>dot(q.n,fin[i].n)))
    let uv=aq72(b),precision=float94(b),prior=segments52(A,a).length,now=segments52(B,b).length
    let relations=compactContact67(b),pane=segments52(b,V).length
    let edges=countEdges120(b)
    assert(geoaudit33(a).uv_sha256===geoaudit33(b).uv_sha256&&checkMap(uv),'diffuser UV')
    assert(!now&&!pane&&!relations.same_count&&!relations.opposite_count&&!precision.zero&&!precision.nr&&dotMin>.99&&!edges.slice(1).some(Boolean),'diffuser '+t)
    luminaire={matches,prior,now,pane,uv,precision,edges,relations,dotMin,checks:glass.checks,clearances}
 }
 let before=eCheck111(A,W),after=eCheck111(B,V)
 let orientation=edge111(B),precision=float94(B),back=back119(B,V,plan.info,.1301)
 let relay=relay119(W,V,plan)
 let support=[urProbe121(A,far,t<2?get(t,'_Gls'):null),urProbe121(B,far,t<2?get(t,'_Gls',true):null)]
 let H=support[1],pass=row=>row.match===row.n
 assert(!after.crossings&&!after.glass&&!after.contacts.same_count&&!after.contactsWin.same_count,'intersections '+t)
 assert(checkMap(after.windowUV),'window charts '+t)
 assert(!precision.zero&&!precision.nr&&!precision.uv&&!orientation.length,'precision '+t)
 assert(!back.counts[1]&&!back.counts[2]&&back.counts[0]===V.t.length/3*5,'backing '+t)
 assert(!relay.missing&&relay.count===V.t.length&&relay.maxUV<1.e-6&&relay.maxCentreUV<1.e-6&&relay.maxDepth<.00001,'transfer '+t+' '+JSON.stringify(relay))
 assert(H.ribs.every(r=>pass(r.face)&&r.crown.match>=40),'fins')
 assert([H.step,H.topEdges,H.grade,H.body,H.cap].every(pass),'landing or crown')
 assert(H.fixtures.every(q=>pass(q.floor)&&pass(q.lid)),'lamp bearing')
 const build=t<2?{stats:body.stats,clip:body.passes,fix:body.fix}:{stats:far.stats,charts:body.charts.length,used:body.used,posts:far.posts,terrace:far.terrace}
 let lampBefore=urFixture121(A,t),lampAfter=urFixture121(B,t)
 assert(lampAfter.focus.every(q=>!q.back&&!q.missing&&q.body.components===1),'isolated lamp')
 if(t<2)assert(lampAfter.stays.length===8&&lampAfter.stays.every(q=>q.tips[0]===q.n&&q.tips[1]>q.top+.013&&q.lid[2]<q.top-.0099&&q.cup[0]>=2&&q.cup[1]>q.bottom+.0024),'lamp bearings')
 return {lampBefore,lampAfter,build,plan:plan.info,vertex,window,luminaire,before,after,support,back,relay,orientation,precision,edgeCounts:[A,B].map(countEdges120)}
}
function urStats121(get){
 const A=[0,1,2].map(t=>get(t)),B=A.map((_,t)=>get(t,'',true)),W=A.map((_,t)=>get(t,'_Win')),V=A.map((_,t)=>get(t,'_Win',true))
 let plans=[0,1,2].map(t=>t<2?urPanes121(A[t],W[t]):urPanes121(A[1],W[1],W[2]))
 let seq=(a,b)=>a.flatMap((m,i)=>[m,b[i]]),M=seq(A,B),X=seq(W,V)
 const dir=round111().map(q=>({...q,w:122,W:497,H:408,origin:[0,0,18]}))
 let panes=plans.map((p,i)=>clEffect118(A[i],B[i],W[i],V[i],p,dir))
 const config={w:123,W:520,H:432,rings:[0,10,23,39,56,74],origin:[0,0,19]}
 const transitions=exterior111(M,X,[],config),grid=gridSpec(M)
 let geom={spacing:grid.step,shell:contourStats(M,grid,[[0,2],[1,3],[2,4],[3,5]],[.0161,.067,.117,.25,.51,.704,.716,1.001,2.035,2.758,4.56,7.911,8.56,8.612,9.6,11.16,11.19,14.258,14.31,14.504,14.52,15.4,16.33,16.36,20.17,32.8,36.34,36.652,36.678,38.795,41.71])}
 geom.grid=[[.321752,.64196],[.75,.195],[.149,.51],[.119,.923]].map((off,i)=>{
   let G=gridSpec(M,off)
   return {G,source:gridSurvey(A,G,!i),result:gridSurvey(B,G,!i)}
 })
 const angles=sweep111(16,[0,1,5,12,23,38,51,70,85,89.75],120,[0,0,18],416,354)
 const check=M.map(m=>fastViews111(m,angles,12))
 const oblique=fastViews111(B[2],sweep111(32,[0,1,7,17,35,52,72,80,87],121,[0,0,18],525,419),15)
 const controls=[urControl121(M,.137,[.327,.448]),urControl121(M,.151,[.859,.237])]
 const orthos=urStation121(M)
 for(let j of [1,3,5]){
    assert(!check[j].missing&&!check[j].back,'back face '+j+' '+JSON.stringify(check[j].top.slice(0,3)))
    assert(orthos.result.every(v=>v.rows[j].hit===v.rows[j].n),'station '+j)
 }
 assert(!oblique.missing&&!oblique.back,'oblique '+JSON.stringify(oblique.top.slice(0,4)))
 return {panes,geom,config,transitions,angles,check,oblique,controls,orthos}
}
function measure35(info,get,texture){
 let details=[0,1,2].map(t=>urProof121(get,t)),survey=urStats121(get)
 let atlas=unwrap99(urFar121(get(2),get(1)),6.2,1024,6)
 let maps=verifyMaps(info,urBake121(get(0,'',true),get(2),get(2,'',true),atlas,texture,2),texture,2)
 return {details,...survey,maps}
}
function urStay121(m){
 let scene=scene32(m),G=groupFaces(m),out=[]
 for(let g of G){
   let [l,h]=bbox(g)
   if(l[1]>=-41||l[2]<2.535||l[2]>2.61||h[2]<3)continue
   let P=new Map,faces=new Set(g.arr.map(f=>f.f))
   for(let f of g.arr)for(let p of f.xyz)P.set(p.slice(0,2).join(','),p.slice(0,2))
   let tips=[],seat=[],lid=[],cup=[]
   for(let q of P.values()){
     function probe(z,d){let r=scene.intersect([...q,z],[0,0,d],.5,f=>!faces.has(f.f));return r.i<0?null:z+d*r.d}
     let a=probe(3.192,-1),b=probe(2.421,1),c=probe(2.85,1),d=probe(2.85,-1)
     if(a!=null)tips.push(a)
     if(b!=null)seat.push(b)
     if(c!=null)lid.push(c)
     if(d!=null)cup.push(d)
   }
   let bounds=A=>A.length?[A.length,...nd([Math.min(...A),Math.max(...A)],6)]:[0]
   out.push({id:g.first,bottom:l[2],top:h[2],n:P.size,cup:bounds(cup),seat:bounds(seat),lid:bounds(lid),tips:bounds(tips)})
 }
 return out
}
function urFixture121(m,t){
 let focus=[],G=groupFaces(m),tops=[]
 for(let side of [-1,1]){
    let origin=[side*6.58,-41.27,2.85]
    let parts=G.filter(g=>{let [l,h]=bbox(g);return h[1]<-41&&l[0]*side>0})
    let fs=parts.flatMap(g=>g.arr),probe={faces:fs.map((f,i)=>({...f,f:i}))}
    let distances=parts.map(g=>[g.first,g.arr.length,...bbox(g).map(p=>nd(p,6))])
    let view=fastViews111(probe,sweep111(20,[-45,-12,0,18,43,72],1.35,origin,245,202),2)
    let body=physical122({...probe,faces:probe.faces.map((f,i)=>({...f,f:i}))})
    let measures=scene32(m),profile=[]
    for(let z of [.05,.198,.395,.9,2.43,2.525,2.605,2.611,2.96,3.001,3.006,3.08,3.133,3.151]){
       let data=[]
       for(let a=0;a<179;a++){
          let x=side*6.58+((a+.418)/179-.5)*.74
          let q=measures.intersect([x,-41.5,z],[0,1,0],.51,f=>f.n[1]<-.00001)
          if(q.i>=0)data.push(x)
       }
       profile.push([z,data.length,...data.length?[...nd([Math.min(...data),Math.max(...data)],6)]:[]])
    }
    focus.push({side,distances,body,profile,back:view.back,missing:view.missing,top:view.top})
 }
 return {focus,stays:t<2?urStay121(m):[]}
}
// An undirected edge requires an actual triangle contact in object space.
// AABB alone never joins components. Fully enclosed shells may remain separate.
function physical122(m,eps=.00001,keep=32){
 let G=groupFaces(m,.000002),A=G.map(g=>bbox(g)),root=G.map((g,i)=>i),edges=[]
 let tri=[],init=f=>{
   let [a,b,c]=f.xyz
   return tri[f.f]??={lo:a.map((q,j)=>Math.min(q,b[j],c[j])),hi:a.map((q,j)=>Math.max(q,b[j],c[j])),e:[sub(b,a),sub(c,b),sub(a,c)]}
 }
 function contact(a,b){
    let x=init(a),y=init(b)
    for(let i=0;i<3;i++)if(x.hi[i]+eps<y.lo[i]||y.hi[i]+eps<x.lo[i])return false
    let l=a.xyz,r=b.xyz
    function separated(n){
       let u=dot(l[0],n),v=dot(l[1],n),w=dot(l[2],n),g=dot(r[0],n),h=dot(r[1],n),i=dot(r[2],n)
       let e=eps*Math.sqrt(dot(n,n))
       return Math.min(u,v,w)>Math.max(g,h,i)+e||Math.min(g,h,i)>Math.max(u,v,w)+e
    }
    if(separated(a.n)||separated(b.n))return false
    for(let e of x.e)for(let f of y.e)if(separated(cross(e,f)))return false
    if(Math.abs(dot(a.n,b.n))>.999999){
       for(let e of x.e)if(separated(cross(e,a.n)))return false
       for(let e of y.e)if(separated(cross(e,b.n)))return false
    }
    return true
 }
 function index(i){while(i!==root[i]){root[i]=root[root[i]];i=root[i]}return i}
 let order=G.map((g,i)=>i).sort((i,j)=>A[i][0][0]-A[j][0][0])
 for(let [p,i] of order.entries()){
    let [l,h]=A[i]
    next:for(let q=p+1;q<order.length;q++){
       let j=order[q],[a,b]=A[j]
       if(a[0]>h[0]+eps)break
       if(a[1]>h[1]+eps||a[2]>h[2]+eps||l[1]>b[1]+eps||l[2]>b[2]+eps||index(i)===index(j))continue
       for(let f of G[i].arr)for(let g of G[j].arr)if(contact(f,g)){
          root[index(i)]=index(j);edges.push([f.f,g.f]);continue next
       }
    }
 }
 let components=new Map
 for(let [i,g] of G.entries()){
    let k=index(i)
    if(!components.has(k))components.set(k,[])
    components.get(k).push(i)
 }
 let pieces=[...components.values()].map(L=>{
    let B=L.map(i=>A[i])
    let min=[0,1,2].map(j=>Math.min(...B.map(q=>q[0][j]))),max=[0,1,2].map(j=>Math.max(...B.map(q=>q[1][j])))
    return {triangles:L.reduce((a,i)=>a+G[i].arr.length,0),ground:min[2]<=eps,groups:L.length,firsts:L.slice(0,9).map(i=>G[i].first),lower:nd(min,6),upper:nd(max,6)}
 }).sort((a,b)=>b.triangles-a.triangles)
 return {eps,groups:G.length,joined:edges.length,components:pieces.length,offGround:pieces.filter(g=>!g.ground).length,first:pieces.slice(0,keep)}
}
function file35(f,trial=false){
 const meta=trial?report.final:report.original
 assert(meta[f]&&f.split(/[\\/]/).length===1,'not listed')
 const bytes=loadData(join(root[trial?1:0],report.key,f))
 assert(shaFile(bytes)===meta[f],'wrong file '+f)
 return bytes
}
function source35(l,layer='',trial=false){
 const f=report.base+['','_LOD1','_LOD2'][l]+layer+'.fbx'
 const bytes=file35(f,trial),sha=shaFile(bytes)
 let ref=report.source_readback[f],w=trial?report.changed[f]:null
 const expected=w?w.uv_sha256:ref.uv_sha
 if(w)ref={...ref,bounds:w.bounds_m,triangles:w.triangles,bytes:w.bytes,sha}
 assert(sha===ref.sha&&bytes.length===ref.bytes)
 const records=readMesh(bytes)
 assert(records.length===1&&records[0].doc.version===ref.version)
 let m=oriented33({...records[0],bytes,ref,sha,f})
 assert(shaFile(new Uint8Array(new Float32Array(m.q).buffer))===expected&&m.t.length===3*ref.triangles,'array '+f)
 check35(images34(m),ref.images,'image names')
 if(w)standardTail(bytes,m.doc)
 if(w)check35(geoaudit33(m),w,'model '+f)
 return m
}
function texture35(tag,trial=false,near=false){return png34(file35(report.base+(near?'_':'_LOD2_')+tag+'.png',trial))}
function start35(){
 for(let f of Object.keys(report.final)){
  if(f.endsWith('.fbx')){
    let ext=f.slice(report.base.length,-4),l=ext.startsWith('_LOD2')?2:ext.startsWith('_LOD1')?1:0
    let layer=ext.replace(/^_LOD[12]/,'')
    source35(l,layer)
    if(report.changed[f])source35(l,layer,true)
    else file35(f,true)
  }else {file35(f);file35(f,true)}
 }
 let result=measure35(report,source35,texture35)
 check35(result,report.test,'evidence')
 let proof=verifyViews55(report,source35,texture35,k=>{
   assert(/^[A-Za-z]+$/.test(k))
   let svg=readFileSync(new URL('./views/'+k+'.svg',import.meta.url),'utf8')
   let data=svg.match(/data:image\/png;base64,([A-Za-z0-9+/=]+)/)
   return png34(new Uint8Array(Buffer.from(data[1],'base64')))
 })
 console.log(JSON.stringify(proof))
 console.log(JSON.stringify({key:report.key,sha256:Object.values(report.changed).map(x=>x.sha256),offline:true,blender:'separate',game:'separate'}))
}
start35()

