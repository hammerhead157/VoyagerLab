process.chdir(__dirname);
const {rescue,mechanism,profiles,frames,sense,decode,first,combine,write,score,empty}=require('./channel.cjs');
const fs=require('fs'),z=require('zlib'),assert=require('assert/strict'),sha=x=>require('crypto').createHash('sha256').update(x).digest('hex');
const passes={},stats={adaptive:empty(),fastAdaptive:empty(),nominal:empty(),stress:empty(),same:empty(),slow:empty()},files={};
let n=0,m,fast,slow;
for(const [name,info] of Object.entries(require('../sources/provenance.json')))if(name.endsWith('.asc')){
 const buf=z.gunzipSync(fs.readFileSync('../sources/'+name+'.gz')),out=Buffer.alloc(buf.length),same=Buffer.alloc(buf.length),final=Buffer.alloc(buf.length),fastFinal=Buffer.alloc(buf.length);
 assert.equal(sha(buf),info.source_sha256);
 for(let i=0;i<buf.length;i+=8,n++){
  if(n%4096===0||n%frames===0){
   let f=n%frames/frames;if(Math.floor(n/frames)%2)f=1-f;
   m=mechanism(f);fast=mechanism(f,profiles.stress);slow=mechanism(f,{...profiles.stress,rate:7.2})
  }
  const x=buf.subarray(i,i+8),c=write(x,255);
  score(stats.nominal,x,255,decode(sense(c,m,n)));
  const {r}=first(c,fast,n);
  score(stats.stress,x,255,r);
  let y=r.ok?r:combine(c,fast,n),v=r.ok?r:combine(c,slow,n);
  score(stats.same,x,255,y);score(stats.slow,x,255,v);
  let t=v.ok?{r:v,passes:r.ok?1:3}:rescue(c,slow,n),u=y.ok?y:rescue(c,fast,n).r;
  passes[t.passes]=(passes[t.passes]||0)+1;score(stats.adaptive,x,255,t.r);score(stats.fastAdaptive,x,255,u);
  final.set(t.r.bytes,i);fastFinal.set(u.bytes,i);
  out.set(v.bytes,i);same.set(y.bytes,i)
 }
 files[name]={original:sha(buf),adaptive:sha(final),fastAdaptive:sha(fastFinal),slow:sha(out),same:sha(same),identical:out.equals(same)};
 console.log(name,n)
}
for(let k of ['nominal','stress'])for(let [field,v] of Object.entries(require('../TapeV3/results.json').raw[k]))assert.equal(stats[k][field],v);
fs.writeFileSync('raw.json',JSON.stringify({stats,files,passes},null,2));console.log(stats)
