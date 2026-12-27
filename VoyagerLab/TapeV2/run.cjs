const T=require('./tape.js'),fs=require('fs'),assert=require('assert/strict'),z=require('zlib'),crypto=require('crypto');
process.chdir(__dirname);
const ws=JSON.parse(fs.readFileSync('../ArchiveDrive/windows.json'));
const source=JSON.parse(fs.readFileSync('../sources/provenance.json'));
let tape=Array(8),n=0,stats={},lines=['mode,start,fault,hex,mask,lost,errors,erasures,ok'];
function write(x,m){
 let w=T.writer(x,m);for(let k=10;k<=160;k+=10)w.advance(k);
 const tr=n++%8;tape[tr]=w.cells.slice();return tr
}
function read(tr,f){
 let r=T.reader(tape[tr],f);for(let k=16;k<=160;k+=16)r.advance(k);return r.finish()
}
assert.equal(T.crc(Buffer.from('123456789')),244);
for(let mode of ['fine','coarse'])for(let w of ws){
 let {data,mask}=w[mode];if(mode==='coarse'&&mask!==255)continue;
 let tr=write(data,mask);
 for(let f of [0,9,10,4,11]){
  let r=read(tr,f),{errors,erasures}=T.count(data,r),s=stats[f]??={n:0,errors:0,erasures:0,blocked:0,undetected:0};
  s.n++;s.errors+=errors;s.erasures+=erasures;s.blocked+=+!r.ok;
  if(r.ok&&(errors||erasures||mask!==r.mask))s.undetected++;
  if(!f){assert.deepEqual(r.bytes,data);assert.equal(r.mask,mask);assert(r.ok)}
  lines.push([mode,w.start,f,Buffer.from(r.bytes).toString('hex'),r.mask,Buffer.from(r.lost).toString('hex'),errors,erasures,+r.ok].join(','))
 }
 assert.deepEqual(read(tr,0).bytes,data)
}
let raw=0,rawBitsWrong=0;
for(let [file,m] of Object.entries(source))if(file.endsWith('.asc')){
 let b=z.gunzipSync(fs.readFileSync('../sources/'+file+'.gz'));
 assert.equal(crypto.createHash('sha256').update(b).digest('hex'),m.source_sha256);
 assert.equal(b.length%8,0);
 let recovered=Buffer.alloc(b.length);
 for(let i=0;i<b.length;i+=8){
  const tr=write(b.subarray(i,i+8),255),r=read(tr,0);
  const bad=read(tr,9);
  const count=T.count(b.subarray(i,i+8),bad);
  if(bad.ok||count.errors!==1||count.erasures)throw Error('fault check');
  rawBitsWrong+=count.errors;
  if(!r.ok||r.mask!==255)throw Error('raw failure');
  recovered.set(r.bytes,i)
 }
 assert(b.equals(recovered));raw+=b.length;console.log(file,raw)
}
n=0;for(let i=0;i<8;i++)write(Array(8).fill(i),255);
for(let i=0;i<8;i++)assert.deepEqual(read(i,0).bytes,Array(8).fill(i));
for(let bit=0;bit<80;bit++){
 let tr=write([11,4,1,1,0,11,9,12],255);
 tape[tr][2*bit]*=-1;tape[tr][2*bit+1]*=-1;
 assert(!read(tr,0).ok)
}
fs.writeFileSync('bits.csv',lines.join('\n'));
fs.writeFileSync('summary.json',JSON.stringify({stats,raw,rawBitsWrong},null,2));console.log(stats)
