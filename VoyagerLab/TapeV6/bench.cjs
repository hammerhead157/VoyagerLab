process.chdir(__dirname);
const fs=require('fs'),assert=require('assert/strict'),C=require('../TapeV4/channel.cjs'),sha=x=>require('crypto').createHash('sha256').update(x).digest('hex');
const b=fs.readFileSync('watch43.rom'),rom=Array.from({length:28},(_,i)=>b.readUInt16LE(i*2));
const V=require('./engine.js')(C.T.crc,require('./voltage.cjs'),rom);
module.exports={V,C,rom};
if(require.main===module){
let n=0;
for(const line of fs.readFileSync('../TapeV5/forecast.csv','utf8').trim().split('\n').slice(1)){
 const r=line.split(',');assert.equal(V.watch(r[2].split(' ').map(Number),+r[3]),+r[6]);n++
}
assert.equal(n,13680);
for(let m=0;m<255;m++)assert.equal(V.watch(Array(8).fill(0),0,m),1);
let x=[11,4,1,1,0,11,9,12],c=V.write(x,255);
const flip=(a,i)=>{a[2*i]*=-1;a[2*i+1]*=-1};
for(let i=0;i<88;i++){
 const a=c.slice();flip(a,i);let r=V.correct(a);assert(r.ok&&r.mask===255);assert.deepEqual(r.bytes,x);
 for(let j=i+1;j<88;j++){let d=a.slice();flip(d,j);assert(!V.correct(d).ok)}
}
console.log('Forecast and exhaustive single/double tests passed');
const rows=require('../ArchiveDrive/windows.json').filter(w=>w.fine.mask===255),L=require('../TapeV5/lock.json'),report={};
let state=L.seed;function rnd(){state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296}
for(const name of L.scenarios){
 let m,s=report[name]={v5:C.empty(),v6:C.empty(),first:C.empty(),passes:0};
 for(let i=0;i<rows.length;i++){
  let x=rows[i].fine.data,a=C.write(x,255),b=V.write(x,255);
  assert.deepEqual(a,b.slice(0,160));
  if(i%8===0){
   let opt={};
   if(name==='stress')opt=C.profiles.stress;
   if(name==='drift')opt={retention:.69+.24*Math.cos(i*2*Math.PI/371+.7),noise:.175};
   if(name==='bursts')opt=rnd()<.25?C.profiles.stress:{};
   m=C.mechanism(i/rows.length,opt)
  }
  if(name==='random'&&rnd()<.25||name==='permanent'&&i%64<16){flip(a,24);flip(b,24)}
  const seed=L.seed+i+100000*L.scenarios.indexOf(name);
  let {r}=C.first(a,m,seed);
  if(!r.ok)r=C.combine(a,m,seed);if(!r.ok)r=C.rescue(a,m,seed).r;
  let t=V.recover(b,m,seed);
  if(i>=8){
   C.score(s.v5,x,255,r);C.score(s.v6,x,255,t);C.score(s.first,x,255,t.first);s.passes+=t.passes
  }
 }
 assert.equal(s.v5.rejected,require('../TapeV5/results.json')[name].rejected);
 console.log(name,s.v5.rejected,s.v6.rejected,s.v6.silent,s.v6.errors,s.v6.erasures)
}
fs.writeFileSync('paired.json',JSON.stringify(report,null,2));
const files={},stats={v5:C.empty(),v6:C.empty(),clean:C.empty()};
let idx=0,m;
for(let [file,info] of Object.entries(require('../sources/provenance.json')))if(file.endsWith('.asc')){
 const buf=require('zlib').gunzipSync(fs.readFileSync('../sources/'+file+'.gz'));assert.equal(sha(buf),info.source_sha256);
 let out=Buffer.alloc(buf.length);
 for(let i=0;i<buf.length;i+=8,idx++){
  if(idx%4096===0)m=C.mechanism((idx%C.frames)/C.frames);
  const x=buf.subarray(i,i+8),a=C.write(x,255),b=V.write(x,255);
  C.score(stats.clean,x,255,V.recover(b,m,idx,1));
  flip(a,24);flip(b,24);
  let r=C.first(a,m,idx).r;
  if(!r.ok)r=C.combine(a,m,idx);if(!r.ok)r=C.rescue(a,m,idx).r;
  const t=V.recover(b,m,idx,1);
  C.score(stats.v5,x,255,r);C.score(stats.v6,x,255,t);out.set(t.bytes,i)
 }
 files[file]={source:sha(buf),recovered:sha(out)};assert(out.equals(buf));console.log(file,idx)
}
fs.writeFileSync('raw.json',JSON.stringify({stats,files},null,2));console.log(stats)
}
