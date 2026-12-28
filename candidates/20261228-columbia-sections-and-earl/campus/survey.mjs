// Three-tier local height & contact measurements. Read-only, no dependencies beyond Node.js.
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { createHash } from 'node:crypto'
import { inflateSync, gunzipSync } from 'node:zlib'
const shaFile = data => createHash('sha256').update(data).digest('hex')
const assert = (x,msg='invalid record') => { if(!x) throw Error(String(msg)) }
const zblock = (data,n) => new Uint8Array(inflateSync(data,{maxOutputLength:n}))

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

function readPoly(data,fields=null){
 const doc=readFBX(data,fields),ob=node(doc,'Objects'),G=ob.nodes.filter(q=>q.name==='Geometry'&&q.props[2]==='Mesh')
 assert(G.length>0,'no mesh')
 return G.map(g=>{
  let p=val(g,'Vertices'),t=val(g,'PolygonVertexIndex').slice()
  let tris=[],loops=[],j=0
  for(let i=0;i<t.length;i++)if(t[i]<0){
     let n=i+1-j;assert(n===3||n===4,'unsupported polygon')
     for(let k of(n===3?[0,1,2]:[0,1,2,0,2,3])){
       let a=t[k+j];tris.push(a<0?~a:a);loops.push(k+j)
     }
     j=i+1
  }
  assert(j===t.length)
  let uv=node(g,'LayerElementUV'),coord=val(uv,'UV'),idx=val(uv,'UVIndex')
  assert(val(uv,'MappingInformationType')==='ByPolygonVertex'&&idx?.length===t.length,'UV domain')
  t=Int32Array.from(tris);idx=Int32Array.from(loops.map(i=>idx[i]))
  let q=new Float64Array(t.length*2);for(let i=0;i<idx.length;i++){q[2*i]=coord[2*idx[i]];q[2*i+1]=coord[2*idx[i]+1]}
  let m=ob.nodes.find(v=>v.name==='Model'&&v.props[2]==='Mesh')
  const props=x=>Object.fromEntries((node(x,'Properties70')?.nodes||[]).filter(n=>n.name==='P').map(v=>[v.props[0],v.props.slice(4)]))
  let tr=props(m),settings=props(node(doc,'GlobalSettings'))
  return {doc,g,p,t,q,tr,settings,idx,loops}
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

function quant(a,prob=[0,.05,.5,.95,1],dec=5){
 let p=Array.from(a).filter(x=>Number.isFinite(x)).sort((a,b)=>a-b)
 return p.length?nd(prob.map(x=>p[Math.min(p.length-1,Math.round((p.length-1)*x))]),dec):[]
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


function fileName(r,t,layer=''){return r.base+['','_LOD1','_LOD2'][t]+layer+'.fbx'}
function toWorld(b,f,ref,rebuild=false){
 let raw=readPoly(b);assert(raw.length===1,'single mesh '+f)
 let m=raw[0],sha=shaFile(b)
 assert(m.doc.version===ref.version,'FBX '+f)
 if(!rebuild){
    assert(b.length===ref.bytes&&sha===ref.sha&&m.t.length===ref.triangles*3,'readback '+f)
    assert(shaFile(new Uint8Array(new Float32Array(m.q).buffer))===ref.uv_sha,'UV hash '+f)
 }
 let rot=m.tr['Lcl Rotation']||[0,0,0],axis=[[0,1,2,1,1,1],[0,2,1,1,-1,1],[0,1,2,1,-1,-1],[0,2,1,1,1,-1]][(Math.round(rot[0]/90)+5)%4]
 let bounds=limits(m.p),dest=[0,1].map(j=>[0,1,2].map(k=>axis[k+3]*bounds[axis[k+3]>0?j:1-j][axis[k]]))
 if(!rebuild)assert(dest.every((p,i)=>Math.abs(p[2]-(ref.z||ref.bounds.map(v=>v[2]))[i])<.00008),'vertical extrema '+f)
 let r=oriented33({...m,bytes:b,ref:{...ref,bounds:dest},f,sha})
 return r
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

function sample52(tex,u,v,c=3){
 const {W,H,colors,c:C}=tex
 if(c>=C)return c===3?255:0
 let a=u*W-.5,b=(1-v)*H-.5,i=Math.floor(a),j=Math.floor(b),x=a-i,y=b-j
 let x0=(i+W)%W,x1=(i+1+W)%W,y0=(j+H)%H*W,y1=(j+H+1)%H*W
 return (1-y)*((1-x)*colors[(x0+y0)*C+c]+x*colors[(x1+y0)*C+c])+y*((1-x)*colors[(x0+y1)*C+c]+x*colors[(x1+y1)*C+c])
}


function prepareMask(m,atlas){
 const {W,H,colors,c}=atlas
 assert(W*H<17000000)
 let marked=new Set(),pixels=0
 if(c===4){
   let sum=new Uint32Array((W+1)*(H+1))
   for(let j=0;j<H;j++){
      let cnt=0
      for(let i=0;i<W;i++){
         let k=i+j*W
         if(colors[4*k+3]<128){pixels++;cnt++}
         sum[(j+1)*(W+1)+i+1]=cnt+sum[j*(W+1)+i+1]
      }
   }
   for(let f of planes(m)){
      let [a,b]=limits(f.uv.flat(),2),x0=Math.floor(a[0]*W-.5),x1=Math.ceil(b[0]*W+.5),y0=Math.floor((1-b[1])*H-.5),y1=Math.ceil((1-a[1])*H+.5)
      if(x0<0||x1>W||y0<0||y1>H||sum[y1*(W+1)+x1]-sum[y1*(W+1)+x0]-sum[y0*(W+1)+x1]+sum[y0*(W+1)+x0]>0)marked.add(f.f)
   }
 }
 const masked=(u,v)=>sample52(atlas,u,v,3)<127.5
 return {marked,masked,pixels}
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
 let [p,q]=limits(ms.flatMap(m=>m.ref.bounds.flat()))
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
function summarizeLayers(ms){
 const grid=gridSpec(ms),other={...grid,off:[.812149,.17787]}
 let rows=gridSurvey(ms,grid),control=gridSurvey(ms,other,false),sections=contourStats(ms,grid)
 let models=ms.map(m=>{
   let [a,b]=limits(m.p),fs=planes(m),peak=fs.flatMap(f=>f.xyz.filter(p=>p[2]>=b[2]-.001)),foot=fs.filter(t=>t.xyz.every(p=>p[2]<=.05)&&Math.abs(t.n[2])>.99999)
   let flat=[-1,1].map(sign=>+foot.reduce((s,f)=>s+(sign*f.n[2]>0?f.area:0),0).toFixed(5))
   return {name:m.f,sha256:m.sha,triangles:fs.length,bounds:[nd(a,6),nd(b,6)],peak:limits(peak.flat()).map(p=>nd(p,6)),flatFaceArea:flat}
 })
 return {models,grid,rows,control_offset:other.off,control,sections}
}

// Segment distances along the section, used to interpret the discontinuities of a directional profile.
function segments(m,z) {
 let spans=[]
 for(let f of planes(m)){
   let s=[]
   for(let j=0;j<3;j++){
     let k=(j+1)%3,p=f.xyz[j],q=f.xyz[k]
     if((p[2]<z)===(q[2]<z))continue
     let t=(z-p[2])/(q[2]-p[2]),a=plus(p,sub(q,p),t)
     s.push([a[0],a[1],...plus(f.uv[j],sub(f.uv[k],f.uv[j]),t)])
   }
   if(s.length!==2)continue
   let [a,b]=s,d=sub(b,a),dist=Math.hypot(d[0],d[1])
   if(dist<1e-9)continue
   function emit(t,h){
      if(h<=t) return
      let v=d[0]*(h-t),w=d[1]*(h-t)
      spans.push({x:a[0]+d[0]*t,y:a[1]+d[1]*t,v,w,l:v*v+w*w,f:f.f})
   }
   if(!m.mask?.marked.has(f.f)){emit(0,1);continue}
   let steps=Math.ceil(dist/.0025),start=null
   for(let j=0;j<steps;j++){
      let t=(j+.5)/steps,open=!m.mask.masked(a[2]+t*d[2],a[3]+t*d[3])
      if(open&&start===null)start=j/steps
      if(!open&&start!==null){emit(start,j/steps);start=null}
   }
   if(start!==null)emit(start,1)
 }
 return spans
}
function directionalDistance(S,T,spacing=.018){
 let peak=-1,worst=null,A=[],over5=0,over15=0
 assert(S.length>0&&T.length>0)
 // AABB tree over target segments. Split deterministically at the median segment centre.
 function bvh(v){
   let l=Infinity,b=l,r=-l,t=-l
   for(let f of v){
      l=Math.min(l,f.x,f.x+f.v);r=Math.max(r,f.x,f.x+f.v)
      b=Math.min(b,f.y,f.y+f.w);t=Math.max(t,f.y,f.y+f.w)
   }
   if(v.length<10)return {l,b,r,t,v}
   v.sort(r-l>t-b?(a,c)=>2*(a.x-c.x)+a.v-c.v:(a,c)=>2*(a.y-c.y)+a.w-c.w)
   let h=v.length>>1
   return {l,b,r,t,L:bvh(v.slice(0,h)),R:bvh(v.slice(h))}
 }
 let tree=bvh(T.slice()),near=null,d,x,y
 function lower(n){return Math.max(0,n.l-x,x-n.r)**2+Math.max(0,n.b-y,y-n.t)**2}
 function search(n){
   if(n.v){
     for(let q of n.v){
       let X=x-q.x,Y=y-q.y,k=Math.max(0,Math.min(1,(X*q.v+Y*q.w)/q.l))
       let delta=(X-k*q.v)**2+(Y-k*q.w)**2
       if(delta<d){d=delta;near=q.f}
     }
   }else{
     let a=lower(n.L),b=lower(n.R)
     if(a<b){if(a<d)search(n.L);if(b<d)search(n.R)}
     else {if(b<d)search(n.R);if(a<d)search(n.L)}
   }
 }
 for(let f of S){
    let n=Math.ceil(Math.sqrt(f.l)/spacing)
    for(let i=0;i<=n;i++){
       x=f.x+f.v*(i/n);y=f.y+f.w*(i/n);d=Infinity;search(tree)
       let h=Math.sqrt(d)
       if(h>peak){peak=h;worst={from:f.f,to:near,xy:nd([x,y],6)}}
       A.push(h);if(h>.05)over5++;if(h>.15)over15++
    }
 }
 return {samples:A.length,over5,over15,metres:quant(A,[.5,.95,.99,1],6),worst}
}
function stepSurfaces(ms){
 // Compare actual horizontal stair faces including the internal part of each tread. Exposed plan is checked separately.
 let band=ms.map(m=>planes(m).filter(f=>f.xyz[0][2]>.1&&f.xyz[0][2]<.71&&f.n[2]>.9999999))
 let surfaces=band.map(fs=>[.2,.4,.6].map(z=>{
   let ts=fs.filter(f=>f.xyz.every(p=>Math.abs(p[2]-z)<.00002))
   if(!ts.length)return null
   let bounds=limits(ts.flatMap(f=>f.xyz.flat()))
   return {faces:ts.map(f=>f.f),bounds:bounds.map(a=>nd(a,6)),area:+ts.reduce((s,f)=>s+f.area,0).toFixed(6)}
 }))
 if(surfaces.some(row=>row.some(t=>t===null)))return {surfaces,exposed:null}
 let [a,b]=limits(band[0].flatMap(f=>f.xyz.flat()))
 let nx=Math.ceil((b[0]-a[0])/.029),ny=Math.ceil((b[1]-a[1])/.029)
 let groups=[0,0,0],disagree=0,miss=[0,0,0],peak=0
 function at(fs,x,y){
   let best=-1
   for(let f of fs){
      let [a,b,c]=f.xyz
      let dx=x-a[0],dy=y-a[1],X=b[0]-a[0],Y=b[1]-a[1],U=c[0]-a[0],V=c[1]-a[1],det=X*V-Y*U
      if(det<=1e-14) continue
      let p=(dx*V-dy*U)/det,q=(X*dy-Y*dx)/det
      if(p<0||q<0||p+q>1)continue
      best=Math.max(best,a[2]+p*(b[2]-a[2])+q*(c[2]-a[2]))
   }
   return best
 }
 for(let i=0;i<nx;i++)for(let j=0;j<ny;j++){
    let x=a[0]+(i+.317)*(b[0]-a[0])/nx,y=a[1]+(j+.599)*(b[1]-a[1])/ny,z=band.map(fs=>at(fs,x,y))
    for(let k=0;k<3;k++)if(z[k]<0)miss[k]++
    let d=Math.max(...z)-Math.min(...z)
    peak=Math.max(peak,d);if(d>.00005)disagree++
    if(z[0]>=.1)groups[Math.round(z[0]*5)-1]++
 }
 return {surfaces,exposed:{nx,ny,groups,disagree,miss,max:+peak.toFixed(7)}}
}
function quadExtra(ms){
 let z=1.2001,seg=ms.map(m=>segments(m,z))
 let steps=stepSurfaces(ms)
 return {z,segments:seg.map(a=>a.length),toFar:directionalDistance(seg[1],seg[2]),toMedium:directionalDistance(seg[2],seg[1]),steps}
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

function earlSteps(ms,long){
 const levels=long?22:8,front=long?-23:-19.5,run=long?9.3:2.8,step=run/levels,rise=long?.153:.20,balcony=front+run
 const lower=long?-16.5:-19.5
 const probe=m=>{
   let body=scene32({faces:planes(m).filter(f=>!f.xyz.every(p=>p[1]>balcony+2.35)&&!f.xyz.every(p=>p[2]>5.2))})
   function height(x,y,z,d,limit){
       let hit=body.intersect([x,y,z],[0,0,d],limit)
       return hit.i<0?null:z+d*hit.d
   }
   function row(){
     let count=0,miss=0,bad=0,peak=0,at=null
     return {take(x,y,v,w){
       count++
       if(v===null){miss++;return}
       let d=Math.abs(w-v)
       if(d>.00005)bad++
       if(d>peak){peak=d;at=[x,y,v,w].map(t=>+t.toFixed(7))}
     },get:()=>({count,miss,bad,peak,at})}
   }
   let top=row(),clear=row(),foot=row(),platform=row(),offset=[.373,.677]
   for(let k=0;k<levels;k++)for(let i=0;i<147;i++)for(let j=0;j<11;j++){
      let x=4.71*((i+offset[0])*2/147-1),y=front+(k+(j+offset[1])/11)*step
      top.take(x,y,height(x,y,4.45,-1,4.5),rise*(k+1))
      let valid=body.intersect([x,y,rise*(k+1)+.012],[0,0,-1],.03,f=>f.n[2]>.999)
      clear.take(x,y,valid.i<0?null:valid.d,.012)
      foot.take(x,y,height(x,y,-.004,1,.02),0)
   }
   for(let i=0;i<123;i++)for(let j=0;j<37;j++){
       let x=2.71*((i+.269)*2/123-1),y=balcony+.075+(j+.836)*1.25/37
       // Skip the porch columns when asking for the landing slab.
       let hit=body.intersect([x,y,rise*levels+.025],[0,0,-1],.055)
       platform.take(x,y,hit.i<0?null:rise*levels+.025-hit.d,rise*levels)
   }
   let edges=[],ledge=row()
   for(let side of [-1,1]){
      let pos0=side===1?6.4:-11.5,pos1=side===1?11.5:-6.4
      for(let inset of [0,.15]){
         for(let axis of [0,1])for(let high of [0,1]){
            let start=[pos0+inset,lower+inset],end=[pos1-inset,lower+2.30-inset],along=1-axis
            let A=(high?-1:1)*(inset===0?1:-1),r=row()
            for(let z of [.005,.04,.074])for(let k=0;k<151;k++){
               let p=[0,0,z],n=[0,0,0],w=(high?end:start)[axis]
               p[axis]=w-.024*A;p[along]=start[along]+(.01+.98*(k+.317)/151)*(end[along]-start[along])
               n[axis]=A
               let q=body.intersect(p,n,.048,f=>Math.abs(f.n[axis])>.999)
               r.take(p[0],p[1],q.i<0?null:q.d,.024)
               if(z===.04){
                 let x=p[0]+.085*n[0],y=p[1]+.085*n[1]
                 let h=body.intersect([x,y,.113],[0,0,-1],.066,f=>f.n[2]>.999);let hit=h.i<0?null:.113-h.d
                 ledge.take(x,y,hit,.08)
               }
            }
            edges.push({side,inset,axis,high,...r.get()})
         }
      }
   }
   let extent=[]
   for(let h of [.025,.175,.3001,.425,.61,.75,1.1]){
      let X=[]
      for(let sign of [-1,1])for(let i=0;i<200;i++){
         let y=front+(i+.403)*step/200*levels
         let q=body.intersect([5.81*sign,y,h],[-sign,0,0],2.01)
         X.push(q.i<0?null:5.81-q.d)
      }
      extent.push(X)
   }
   return {top:top.get(),clear:clear.get(),foot:foot.get(),landing:platform.get(),curbCap:ledge.get(),curb:edges,extent}
 }
 let results=ms.map(probe)
 function width(a,b){
    return a.extent.map((row,i)=>{
       let absent=0,err=[]
       for(let [j,v] of row.entries()){
          let u=b.extent[i][j]
          if((v===null)!==(u===null))absent++
          if(v!==null&&u!==null)err.push(Math.abs(v-u))
       }
       return {count:err.length,lost:absent,over5:err.filter(z=>z>.05).length,sum_m:err.reduce((a,b)=>a+b,0),errors:quant(err)}
    })
 }
 let offsets=results.slice(1).map((r,i)=>width(results[i],r))
 for(let r of results)delete r.extent
 return {levels,run,rise,front,results,offsets}
}

function recalculate(reference,fetchFile){
 const {asset,base,ref,stage}=reference
 assert(/^(Penn|Columbia|Chicago)\/[A-Za-z0-9_-]+$/.test(asset)&&/^[0-9A-Za-z_-]+$/.test(base))
 let ms=['','_LOD1','_LOD2'].map(tier=>{
   let f=base+tier+'.fbx'
   let bytes=fetchFile(asset,f)
   return toWorld(bytes,f,ref[f])
 })
 let output={asset,stage,base,...summarizeLayers(ms)}
 if(reference.alpha){
    let f=base+'_LOD2_BaseColor.png',d=fetchFile(asset,f)
    assert(shaFile(d)===reference.alpha,'alpha SHA '+asset)
    let t=png34(d),h=prepareMask(ms[2],t),mark={file:f,sha:reference.alpha,width:t.W,height:t.H,lowAlpha:h.pixels,possible:h.marked.size}
    ms[2].mask=h
    let section=contourStats(ms,output.grid,[[1,2]])
    let surfaces=gridSurvey(ms,output.grid)[1]
    let control=gridSurvey(ms,{...output.grid,off:output.control_offset},false)[1]
    output.alpha={...mark,section,surfaces,control}
 }
 if(asset==='Columbia/EarlHall')output.stairs=earlSteps(ms,base.endsWith('_3x6'))
 if(reference.section_check)output.detail=quadExtra(ms)
 return output
}
function checkValues(x,y,name){
 if(typeof x==='number'&&typeof y==='number'){
   assert(Number.isFinite(y)&&Math.abs(y-x)<=1.1e-6,name+' '+x+' vs '+y)
 }else if(x&&typeof x==='object'){
   assert(y&&typeof y==='object'&&Array.isArray(x)===Array.isArray(y)&&Object.keys(y).length===Object.keys(x).length,name)
   for(let [k,v]of Object.entries(x))checkValues(v,y[k],name+'.'+k)
 }else assert(x===y,name)
}
function execute(){
 const [root,...only]=process.argv.slice(2)
 assert(root,'node survey.mjs FULL_ROOT [Campus/Name ...]')
 const ref=JSON.parse(readFileSync(new URL('./references.json',import.meta.url),'utf8'))
 const compressed=readFileSync(new URL('./measurements.json.gz',import.meta.url))
 assert(shaFile(compressed)===ref.sha256,'evidence digest')
 const record=JSON.parse(gunzipSync(compressed,{maxOutputLength:16000000}).toString('utf8'))
 if(only[0]==='--trial'){
    const variants=JSON.parse(readFileSync(new URL('./trials.json',import.meta.url),'utf8'))
    assert(only.length===2,'select one separately reconstructed trial')
    let k=only[1],r=ref.trials[k]
    assert(r&&r.asset===k&&variants[k])
    const actual=recalculate(r,(asset,f)=>new Uint8Array(readFileSync(join(root,asset,f))))
    checkValues(variants[k],actual,k)
    console.log('OK trial',k,actual.models.map(m=>m.sha256).join(' '))
    return
 }
 if(only[0]==='--pending'){
    const targets=only.length>1?only.slice(1):Object.keys(ref.pending)
    for(let k of targets) {
      let r=ref.pending[k]
      assert(r&&r.asset===k,'unknown pending selection '+k)
      let d=recalculate(r,(asset,f)=>new Uint8Array(readFileSync(join(root,asset,f))))
      console.log(JSON.stringify(d))
    }
    return
 }
 let wanted=only.length?only:Object.keys(ref.assets)
 assert(Object.keys(record).length===Object.keys(ref.assets).length&&new Set(wanted).size===wanted.length)
 for(let k of wanted){
    let r=ref.assets[k];assert(r&&r.asset===k&&record[k],'unknown selection '+k)
    let d=recalculate(r,(asset,f)=>new Uint8Array(readFileSync(join(root,asset,f))))
    checkValues(record[k],d,k)
    console.log('OK',k,d.models.map(m=>m.sha256).join(' '))
 }
}
execute()
