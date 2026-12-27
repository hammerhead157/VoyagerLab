process.chdir(__dirname);
const fs=require('fs'),z=require('zlib'),assert=require('assert/strict'),hash=require('crypto'),T=require('../TapeV2/tape.js'),{frames,profiles,mechanism,sense}=require('./physics.js');
const read=f=>JSON.parse(fs.readFileSync(f)),ref=read('../TapeV2/summary.json');
let raw={},archive={},idx=0,sha=x=>hash.createHash('sha256').update(x).digest('hex');
function record(data,mask){let w=T.writer(data,mask);w.advance(160);return w.cells}
function check(table,key,x,mask,c,f=0){
 const r=T.reader(c,f);r.advance(160);let y=r.finish(),{errors,erasures}=T.count(x,y);
 let a=table[key]??={blocks:0,errors:0,erasures:0,rejected:0,silent:0};
 a.blocks++;a.errors+=errors;a.erasures+=erasures;a.rejected+=+!y.ok;
 if(y.ok&&(errors||erasures||mask!==y.mask))a.silent++;
 return y
}
let report={raw,archive,files:{},locations:[0,.5,1].map(f=>mechanism(f))};
const rows=read('../ArchiveDrive/windows.json'),prev=read('../ScaleDrive/four.json').batch;
let cache;
for(let k of ['fine','coarse'])for(const w of rows){
 const {data,mask}=w[k];if(k==='coarse'&&mask!==255)continue;
 const c=record(data,mask),a=prev[idx];assert.deepEqual([k,w.start,data,mask],[a[0],a[1],a[3],a[4].mask]);
 if(idx%32===0)cache=Object.fromEntries(Object.entries(profiles).map(([n,p])=>[n,mechanism(idx/13247,p)]));
 for(let [name,m] of Object.entries(cache)){
  let cells=sense(c,m,idx);check(archive,name,data,mask,cells);
  if(name==='nominal')for(let f of [0,4,9,10,11]){
    check(archive,'v2_'+f,data,mask,c,f);check(archive,'v3_'+f,data,mask,cells,f)
  }
 }
 idx++
}
for(let [f,s] of Object.entries(ref.stats)){
 const v=archive['v2_'+f];assert.deepEqual([v.blocks,v.errors,v.erasures,v.rejected,v.silent],[s.n,s.errors,s.erasures,s.blocked,s.undetected])
}
console.log(archive);fs.writeFileSync('preview.json',JSON.stringify(report,null,2));
let n=0,m,weak;
for(let [name,info] of Object.entries(read('../sources/provenance.json')))if(name.endsWith('.asc')){
 const buf=z.gunzipSync(fs.readFileSync('../sources/'+name+'.gz')),recovered=Buffer.alloc(buf.length);
 assert.equal(sha(buf),info.source_sha256);
 for(let i=0;i<buf.length;i+=8,n++){
  const x=buf.subarray(i,i+8),c=record(x,255);
  if(n%4096===0||n%frames===0){
   let f=n%frames/frames;if(Math.floor(n/frames)%2)f=1-f;
   m=mechanism(f);weak=mechanism(f,profiles.stress)
  }
  const y=sense(c,m,n);
  recovered.set(check(raw,'nominal',x,255,y).bytes,i);
  check(raw,'flip',x,255,y,9);
  check(raw,'stress',x,255,sense(c,weak,n));
 }
 report.files[name]={bytes:buf.length,original:sha(buf),recovered:sha(recovered)};
 console.log(name,n)
}
assert.equal(n*8,ref.raw);assert.equal(raw.flip.errors,ref.rawBitsWrong);
fs.writeFileSync('results.json',JSON.stringify(report,null,2));console.log(raw)
