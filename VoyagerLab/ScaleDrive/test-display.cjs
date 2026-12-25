const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url'),pw=require('playwright');
process.chdir(__dirname);
(async()=>{
 const b=await pw.chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking','--enable-unsafe-swiftshader']});
 try{
 const p=await b.newPage({viewport:{width:1440,height:1060}});
 const errors=[];
 p.on('pageerror',e=>{console.error(e);errors.push(e.message)});
 p.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())});
 await p.goto(pathToFileURL(path.resolve('Voyager-Scale.html')).href);
 assert.deepEqual(errors,[]);
 const old=JSON.parse(fs.readFileSync('four.json','utf8'));
 const actual=await p.evaluate(()=>archive.flatMap(([stamp,pts])=>[1,10].map(f=>{
   const lo=Math.min(...pts),step=Math.max(f,Math.ceil((Math.max(...pts)-lo)/255));
   return [stamp,f,decode(pts.map(x=>Math.round((x-lo)/step)))]
 })));
 const idx=new Map(old.batch.filter(r=>r[4].mask===255).map(([m,t,tr,a,z])=>[t+m,z]));
 assert.equal(actual.length,4576);
 for(const [t,f,z] of actual)assert.deepEqual(z,idx.get(t+(f===1?'fine':'coarse')));
 for(const unit of ['1','10']){
  await p.selectOption('#scale',unit);await p.click('#cycle');await p.waitForFunction(()=>mode==='Test complete'&&!job);
  const r=await p.evaluate(()=>({result,note:$('note').textContent,d:$('direct').textContent,s:$('shape').textContent}));
  assert.deepEqual(r.result,idx.get(old.demo+(unit==='1'?'fine':'coarse')));
  assert.equal(r.d,r.result.direct.label);assert.equal(r.s,r.result.shape.label);
  console.log(r.note)
 }
 await p.selectOption('#drop','4');await p.click('#play');await p.waitForFunction(()=>!job);
 const z=await p.evaluate(()=>result);
 for(const k of ['base','tiny','direct','shape'])assert.equal(z[k].label,'Unknown');
 for(const width of [1440,390]){
  await p.setViewportSize({width,height:900});
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
 }
 assert.deepEqual(errors,[]);console.log('All viewer checks passed, including',actual.length,'archive configurations.')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
