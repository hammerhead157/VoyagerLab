// Browser benchmark. No edits to the original HTML, its move() handler or ROMs.
const assert=require('node:assert/strict'),pw=require('playwright'),path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url');
process.chdir(__dirname);
const ws=JSON.parse(fs.readFileSync('../ArchiveDrive/windows.json','utf8'));
(async()=>{
 const b=await pw.chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking','--enable-unsafe-swiftshader']});
 try{
 const p=await b.newPage({viewport:{width:1440,height:920}});
 const errors=[],remote=[];
 p.on('pageerror',e=>{errors.push(e.message);console.error(e.message)});
 p.on('request',r=>{if(!r.url().startsWith('file:'))remote.push(r.url())});
 await p.goto(pathToFileURL(path.resolve('../Drive3D/Voyager-Drive.html')).href);
 const programs=JSON.parse(fs.readFileSync('programs.json','utf8'));
 const install=()=>p.evaluate(extra=>{
   Object.assign(images,extra);
   const original=decode;
   decode=a=>{
    const r=original(a);
    for(const key of Object.keys(extra))r[key.slice(0,-2)]=run(key,a.map(v=>v??0),r.mask);
    return r
   };
 },programs);
 await install();
 const roms=await p.evaluate(()=>[images.base18,images.tiny18,...Object.keys(images).filter(k=>/^(direct|shape)18$/.test(k)).map(k=>images[k])]);
 // Exercise an ordinary real-time cycle before suppressing graphics.
 const demo=ws.find(w=>w.start.startsWith('2012')&&w.fine.mask===255);
 await p.evaluate(data=>{inputs.forEach((e,i)=>{e.value=data[i];e.dispatchEvent(new Event('input'))})},demo.fine.data);
 await p.click('#cycle');await p.waitForFunction(()=>mode==='Test complete'&&!job);
 const live=await p.evaluate(()=>({read,result}));
 assert.deepEqual(live.read,demo.fine.data);
 console.log('Full-speed example',demo.start,live);
 await p.reload();await install();
 const batch=await p.evaluate(blocks=>{
  const plainDecode=decode;
  // The harness only accelerates animation and manages the mask sidecar.
  // Click real track and cycle controls. For each action execute all eight frames.
  let pending=null,now=0,control=false,mask=255;
  refresh=()=>{};render=()=>{};
  window.requestAnimationFrame=cb=>{if(pending)throw Error('parallel frame');pending=cb;return 1};
  decode=a=>control?null:plainDecode(a.map((v,i)=>(mask>>i)&1?v:null));
  const runBlock=(tr,data)=>{
    trackButtons[tr].click();
    for(let i=0;i<8;i++)inputs[i].value=data[i];
    $('preset').value='Custom';$('cycle').click();
    for(const stage of ['Recording','Rewinding','Playing']){
     if(!job||mode!==stage)throw Error('bad transport sequence '+mode);
     const {start,duration}=job;
     for(let j=1;j<=8;j++){
      const f=pending;pending=null;
      f(start+duration*j/8+(j===8?.001:0))
     }
    }
    if(job||pending||pos!==8||JSON.stringify(read)!==JSON.stringify(data))throw Error('transport failure');
    return read.slice()
  };
  const rows=[];
  for(const setting of ['fine','coarse']){
   const subset=setting==='fine'?blocks:blocks.filter(w=>w.fine.mask===255);
   for(let i=0;i<subset.length;i+=7){
    const chunk=subset.slice(i,i+7);
    control=true;
    const masks=runBlock(7,Array.from({length:8},(_,j)=>chunk[j]?.[setting].mask??0));
    control=false;
    chunk.forEach((w,j)=>{
     mask=masks[j];
     const data=runBlock(j,w[setting].data);
     if(!result||result.mask!==mask)throw Error('invalid mask');
     rows.push([setting,w.start,j+1,data,result])
    })
   }
  }
  return rows
 },ws);
 assert.deepEqual(errors,[]);assert.deepEqual(remote,[]);
 assert.deepEqual(batch.find(r=>r[1]===demo.start)[4],live.result);
 fs.writeFileSync(programs.shape18?'four.json':'three.json',JSON.stringify({roms,batch,demo:demo.start,live,remote,errors}));
 console.log('Science blocks',batch.length,'Remote requests',remote.length)
 } finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
