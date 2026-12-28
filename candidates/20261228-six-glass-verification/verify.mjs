// Check literal FBX records, Blender readbacks, the current full index and optionally twelve complete files.
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
import {inflateSync,zstdDecompressSync} from 'node:zlib'
const shaFile=d=>createHash('sha256').update(d).digest('hex')
const zblock=(d,n)=>new Uint8Array(inflateSync(d,{maxOutputLength:n}))
const loadData=file=>new Uint8Array(readFileSync(file))
const assert=(x,t="invalid FBX")=>{if(!x)throw Error(String(t))}
const zread=d=>new Uint8Array(zstdDecompressSync(d,{maxOutputLength:1000000}))
const u16=(d,i)=>d[i]|d[i+1]<<8
const u32=(d,i)=>(u16(d,i)|u16(d,i+2)<<16)>>>0
const str=(d,i,n)=>String.fromCharCode(...d.subarray(i,i+n))

// Read only literal node and property spans from a delta, without creating a placeholder FBX.
function readProps115(frame){
 const {part,holes,total}=frame,used=new Set()
 const take=(p,n)=>{let v=part.find(q=>p>=q.start&&p+n<=q.start+q.bytes.length);assert(v,"nonliteral FBX property");return v.bytes.subarray(p-v.start,p+n-v.start)}
 const data=(p,n)=>new DataView(take(p,n).slice().buffer)
 let d={length:total},str=(d,p,n)=>String.fromCharCode(...take(p,n)),u32=(d,p)=>data(p,4).getUint32(0,true)
  assert(str(d,0,18)==="Kaydara FBX Binary","not an FBX")
  const version=u32(d,23),wide=version>=7500,nt=wide?25:13
  let view={getInt16:p=>data(p,2).getInt16(0,true),getInt32:p=>data(p,4).getInt32(0,true),getFloat32:p=>data(p,4).getFloat32(0,true),getFloat64:p=>data(p,8).getFloat64(0,true),getBigInt64:p=>data(p,8).getBigInt64(0,true)},pos=27
  function word(){let q=u32(d,pos);pos+=4;return q}
  function big(){let l=word();return wide?l+word()*4294967296:l}
  function advance(n){let h=pos;pos+=n;assert(pos<=d.length);return h}
  function prop(){
    const k=String.fromCharCode(take(pos++,1)[0]);
    switch(k){
     case 'Y':return view.getInt16(advance(2),true)
     case 'I':return view.getInt32(advance(4),true)
     case 'F':return view.getFloat32(advance(4),true)
     case 'D':return view.getFloat64(advance(8),true)
     case 'C':return take(pos++,1)[0]
     case 'L':return view.getBigInt64(advance(8),true).toString()
     case 'R':case 'S':{
      let n=word(),at=advance(n);return k==='S'&&n<64000?str(d,at,n):take(at,n)
     }
     default:{
       let width={f:4,i:4,d:8,l:8,b:1,c:1}[k];assert(width,'unsupported FBX type '+k)
       let n=word(),method=word(),size=word(),at=advance(size)
       assert(method===0||method===1)
       if(method===1){let h=holes.get(at);assert(h&&h.raw===n*width&&h.size===size&&!used.has(at),"property range");used.add(at)}
       else{assert(size===n*width);take(at,size)}
       return {items:n,method,compressed:size,at}
     }
    }
  }
  function parse(depth){
    assert(depth<45)
    let begin=pos,end=big(),count=big(),bytes=big(),ln=take(pos++,1)[0]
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
  assert(used.size===holes.size);return {version,nodes}
}
const node=(root,path)=>path.split('/').reduce((z,n)=>z?.nodes.find(t=>t.name===n),root)
const val=(root,path)=>node(root,path)?.props[0]

function sparse115(raw,size){
 let code=str(raw,0,1),L=u32(raw,1),pos=5,off=0,part=[],holes=new Map()
 assert((code==='F'||code==='D')&&L>0&&L<100)
 for(let i=0;i<L;i++){
    let count=u32(raw,pos),len=u32(raw,pos+4),zlen=code==='F'?len:u32(raw,pos+8)
    pos+=code==='F'?8:12
    assert(count>=12&&pos+count+zlen<=raw.length)
    let bytes=raw.subarray(pos,pos+count),s=u32(bytes,count-4)
    part.push({start:off,bytes})
    off+=count
    assert(s>0&&u32(bytes,count-8)===1)
    holes.set(off,{raw:len,size:s})
    off+=s;pos+=count+zlen
 }
 part.push({start:off,bytes:raw.subarray(pos)})
 assert(off+raw.length-pos===size,'logical length')
 return {part,holes,total:size}
}
function examine115(frame){
 let doc=readProps115(frame),objects=node(doc,"Objects"),def=node(doc,'Definitions'),global=node(doc,'GlobalSettings/Properties70')
 let found=[],files=[],byType={},arrayLengths={}
 function walk(q){
    if(['Material','Video','Texture','LayerElementMaterial','LayeredTexture','FileName','Filename','RelativeFilename'].includes(q.name))found.push(q.name)
    for(let a of q.props||[]){
       if(typeof a==='string'){
          if(/\.(png|jpg|jpeg|dds|tif|tga|bmp|exr)$/i.test(a))files.push(a)
          if(['Material','Video','Texture','LayerElementMaterial','LayeredTexture'].includes(a))found.push(a)
       }else if(a?.items)arrayLengths[q.name]=a.items
    }
    for(let t of q.nodes||[])walk(t)
 }
 walk(doc)
 for(let n of objects.nodes)byType[n.name]=(byType[n.name]||0)+1
 let model=objects.nodes.find(t=>t.name==='Model'),geom=objects.nodes.find(t=>t.name==='Geometry')
 const prop=(p,n)=>p.nodes.find(t=>t.name==='P'&&t.props[0]===n)?.props.slice(4)
 let props=node(model,"Properties70"),scale=prop(props,"Lcl Scaling")||[1,1,1],units=prop(global,'UnitScaleFactor')[0],effective=scale.map(x=>x*units/100)
 return {version:doc.version,definitions:def.nodes.filter(p=>p.name==='ObjectType').map(p=>p.props[0]),byType,material:found,files:[...new Set(files)].sort(),model:model.props[1].split('\x00')[0],units_cm:units,scale,metres:effective,rotation:prop(props,"Lcl Rotation")||[0,0,0],axes:['CoordAxis','UpAxis','FrontAxis'].map(p=>[prop(global,p)[0],prop(global,p+'Sign')[0]]),vertices:val(geom,'Vertices').items/3,indices:val(geom,'PolygonVertexIndex').items,uv_indices:val(geom,'LayerElementUV/UVIndex').items,arrays:frame.holes.size}
}
function compareStatic115(frame,bytes){
 assert(bytes.length===frame.total)
 let checked=0
 for(let {start,bytes:chunk} of frame.part){
    for(let k=0;k<chunk.length;k++)assert(chunk[k]===bytes[start+k],'literal mismatch')
    checked+=chunk.length
 }
 return checked
}
function mesh115(raw,r){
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

function images34(m) {
 let refs=new Set()
 function walk(n){
   for(let s of n.props||[])if(typeof s==='string'&&s.toLowerCase().endsWith('.png')){assert(!s.includes('\\')&&!s.includes('/'),'absolute image');refs.add(s)}
   for(let v of n.nodes||[])walk(v)
 }
 walk(m.doc);return [...refs].sort()
}


 const items=readMesh(raw)
 assert(items.length===1)
 let m=items[0],uv32=shaFile(new Uint8Array(new Float32Array(m.q).buffer))
 assert(m.p.every(Number.isFinite)&&m.q.every(Number.isFinite))
 assert(uv32===r.uv_sha&&m.t.length===3*r.triangles&&images34(m).length===0,"mesh attributes")
 let audit={triangles:m.t.length/3,uv32,flat:0,halfFlat:0,reverse:0}
 for(let i=0;i<m.q.length;i+=6){
   let signed=c=>{
      let u=c(m.q[i]),v=c(m.q[i+1])
      return (c(m.q[i+2])-u)*(c(m.q[i+5])-v)-(c(m.q[i+3])-v)*(c(m.q[i+4])-u)
   }
   let a=signed(Math.fround),b=signed(Math.f16round)
   if(!a)audit.flat++
   if(!b)audit.halfFlat++
   if(a*b<0)audit.reverse++
 }
 assert(!audit.flat&&!audit.halfFlat&&!audit.reverse,"glass UV")
 return audit
}
function glass115(get,patch,loadMember){
 const old='20261226-roof-reference',fix='20261227-entrance-roof-glass',lamp='20261227-hamilton-terrace-and-west-wing'
 const baseline='20261227-morningside-apse-and-sills',full=get(baseline,'full.json'),packages=get(baseline,'packages.json')
 const names=['DodgeHall','HamiltonHall','KentHall','MathematicsHall','PhilosophyHall','PupinHall']
 let stages=[old,fix,lamp],patches=stages.map(k=>get(k,'patches/manifest.json').assets),records=[],measured=[]
 for(let name of names){
    const asset='Columbia/'+name,stem=full[asset].base
    const reference=name==='HamiltonHall'?lamp:'20261227-morningside-uv-precision'
    const current=get(reference,'records/'+name+'.json').readback,prior=get(fix,'records/'+name+'.json')
    const variants=Object.keys(full[asset].final).filter(x=>x.endsWith('_Gls.fbx')).sort()
    assert(variants.length===2&&variants[0]===stem+'_Gls.fbx'&&variants[1]===stem+'_LOD1_Gls.fbx')
    for(let file of variants){
       let before=prior.old_readback[file],after=prior.new_readback[file],r=current[file]
       for(let key of ['pos_sha','normal_sha','uv_sha','bounds','objects','triangles','version','units_cm']){
          assert(JSON.stringify(before[key])===JSON.stringify(after[key]),file+' changed '+key)
       }
       assert(before.images.length===3&&!after.images.length&&!r.images.length)
       assert(!(r.zero||r.point||r.bad_uv||r.uv_half_zero)&&after.uv_sha===r.uv_sha)
       assert(r.sha===full[asset].final[file],'final mismatch')
       if(name!=='HamiltonHall')assert(after.sha===r.sha)
       let chain=[],final
       for(let i=0;i<(name==='HamiltonHall'?3:2);i++){
          let v=patches[i][asset],a=v.patches[file],s=stages[i],expect=[before,after,r][i]
          if(i)assert(v.original[file]===chain.at(-1).sha,'wrong delta base')
          assert(v.final[file]===expect.sha&&a.bytes===expect.bytes)
          let bytes=patch(s,'patches/'+asset+'/'+file+'.zst',a.delta_sha256)
          assert(shaFile(bytes)===a.delta_sha256&&bytes.length===a.delta_bytes,'delta '+file)
          final=sparse115(zread(bytes),a.bytes)
          let meta=examine115(final)
          assert(meta.byType.Model===1&&meta.byType.Geometry===1)
          assert(meta.version===expect.version&&meta.units_cm===expect.units_cm)
          assert(meta.metres.length===3&&meta.metres.every(t=>Math.abs(t-1)<1e-7))
          assert(meta.indices===expect.triangles*3&&meta.uv_indices===meta.indices)
          assert(JSON.stringify(meta.files)===JSON.stringify([...expect.images].sort()))
          if(i)assert(!meta.material.length&&!meta.files.length)
          else assert(meta.material.length>0)
          chain.push({stage:s,sha:expect.sha,bytes:expect.bytes,delta:a.delta_sha256,metadata:meta})
       }
       const raw=loadMember(asset,file,r.sha)
       if(raw){
          assert(raw.length===r.bytes&&shaFile(raw)===r.sha,'member '+file)
          const literalBytes=compareStatic115(final,raw)
          measured.push({asset,file,literalBytes,...mesh115(raw,r)})
       }
       records.push({asset,file,reference,chain,active:r,zip:packages[asset]})
    }
 }
 return {baseline,records,measured}
}const args=process.argv.slice(2)
if(args.length>1)throw Error('node verify.mjs [COMPLETE_ROOT]')
const expected=JSON.parse(readFileSync(new URL('./glass.json',import.meta.url),'utf8'))
const json=(d,f)=>JSON.parse(readFileSync(new URL('../'+d+'/'+f,import.meta.url),'utf8'))
const delta=(d,f)=>new Uint8Array(readFileSync(new URL('../'+d+'/'+f,import.meta.url)))
const fb=(k,f)=>args[0]?loadData(join(args[0],k,f)):null
const got=glass115(json,delta,fb)
assert(got.baseline===expected.baseline&&JSON.stringify(got.records)===JSON.stringify(expected.records),'ledger mismatch')
if(args.length){
  assert(got.measured.length===12)
  for(let m of expected.measured)assert(JSON.stringify(m)===JSON.stringify(got.measured.find(x=>x.file===m.file)),'mesh verification')
}
console.log(JSON.stringify({records:got.records.length,meshesRead:got.measured.length,editor:'NOT_RUN',game:'NOT_RUN'}))
