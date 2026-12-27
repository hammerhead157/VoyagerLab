const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url'),pw=require('playwright');
process.chdir(__dirname);
(async()=>{
 const b=await pw.chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking','--enable-unsafe-swiftshader']});
 try{
 const p=await b.newPage({viewport:{width:1440,height:1060}});
 const errors=[];
 p.on('pageerror',e=>{console.error(e);errors.push(e.message)});
 p.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())});
 await p.goto(pathToFileURL(path.resolve('Voyager-Tape-V4.html')).href);
 assert.deepEqual(errors,[]);
 for(let f of [0,9,10,4,11,0]){
 await p.selectOption('#drop',String(f));await p.click(f===0&&!(await p.evaluate(()=>tracks[0]))?'#cycle':'#play');await p.waitForFunction(()=>!job);
 const v=await p.evaluate(()=>[read,result.mask,$('note').textContent,tracks[0].cells.length]);
 console.log(v);assert.equal(v[3],160);assert.equal(v[1],f?0:255);
 if(!f)assert.deepEqual(v[0],[11,4,1,1,0,11,9,12])
 }
 assert.deepEqual(errors,[])
 await p.selectOption('#policy','v3');for(const name of ['stress','nominal']){
 await p.selectOption('#scenario',name);await p.click('#play');await p.waitForFunction(()=>!job);
 assert.equal(await p.evaluate(()=>result.mask),name==='stress'?0:255)
 }
 assert.deepEqual(errors,[]);console.log('Stress and recovery passed')
 await p.selectOption('#scenario','stress');
 for(const k of ['same','slow']){
 await p.selectOption('#policy',k);await p.click('#play');await p.waitForFunction(()=>!job);
 let r=await p.evaluate(()=>[result.mask,read,$('trial').textContent]);console.log(r);
 assert(r[2].includes(k==='same'?'21.6 kbps':'7.2 kbps'));assert.equal(r[0],255);assert.deepEqual(r[1],[11,4,1,1,0,11,9,12])
 }
 assert.deepEqual(errors,[])
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
