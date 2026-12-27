process.chdir(__dirname);
const {mechanism,profiles,first,combine,write,score,empty}=require('./channel.cjs');
const fs=require('fs'),assert=require('assert/strict');
const rom=require('../ScaleDrive/programs.json').shape18.rom;
const raw=fs.readFileSync('../ScaleDrive/shape18.rom');
assert.equal(require('crypto').createHash('sha256').update(raw).digest('hex'),'13796333bb536909d8fc44d5f11fe86c21078c8bbc56a61a8706da7817d18dd7');
assert.deepEqual(rom,Array.from({length:63},(_,i)=>raw.readUInt16LE(i*2)));
const source=fs.readFileSync('../TapeV3/Voyager-Tape-V3.html','utf8');
const run=require('vm').runInNewContext(source.slice(source.indexOf('function run(key'),source.indexOf('const presets='))+';run',{images:{shape18:require('../ScaleDrive/programs.json').shape18},labels:['Steady','Ramp','Step','Spike','Frozen','Unknown']});
const windows=require('../ArchiveDrive/windows.json'),rows=[],summary={};
for(const mode of ['fine','coarse'])for(const w of windows)if(mode==='fine'||w.fine.mask===255)rows.push(w[mode]);
const lines=['scenario,index,history,shape,alert,meanAlert,previous,failed,weak,sameOK,slowOK,repeatOK'];
for(const name of ['nominal','stress','varying']){
 let hist=[],prev=false,fast,slow;
 const s=summary[name]={v3:empty(),same:empty(),slow:empty(),repeat:empty(),warnSlow:empty(),shape:{tp:0,fp:0,fn:0,tn:0},mean:{tp:0,fp:0,fn:0,tn:0},last:{tp:0,fp:0,fn:0,tn:0}};
 for(let n=0;n<rows.length;n++){
  if(!n||n===10959)hist=[];
  const label=hist.length===8?run('shape18',hist,255).label:'Warmup';
  const alarm=['Step','Spike','Ramp'].includes(label),threshold=hist.reduce((a,b)=>a+b,0)>=64;
  const {data,mask}=rows[n],c=write(data,mask);
  if(n%32===0){
   const opts=name==='varying'?{retention:.68+.25*Math.cos(n*2*Math.PI/512),noise:.17}:profiles[name];
   fast=mechanism(n/rows.length,opts);slow=mechanism(n/rows.length,{...opts,rate:7.2})
  }
  const {r,weak}=first(c,fast,n);
  const same=r.ok?r:combine(c,fast,n),low=r.ok?r:combine(c,slow,n),repeat=r.ok?r:combine(c,fast,n,true);
  const proactive=alarm?first(c,slow,n).r:r;
  for(const [key,y] of [['v3',r],['same',same],['slow',low],['repeat',repeat],['warnSlow',proactive]])score(s[key],data,mask,y);
  if(hist.length===8){
   for(const [key,p] of [['shape',alarm],['mean',threshold],['last',prev]])s[key][p?(r.ok?'fp':'tp'):(r.ok?'tn':'fn')]++;
   lines.push([name,n,hist.join(' '),label,+alarm,+threshold,+prev,+!r.ok,weak,+same.ok,+low.ok,+repeat.ok].join(','))
   hist.shift()
  }
  hist.push(weak);prev=!r.ok
 }
 if(name!=='varying')for(let [key,v] of Object.entries(require('../TapeV3/results.json').archive[name]))assert.equal(s.v3[key],v);
 console.log(name,s.shape,s.mean,s.last,s.v3.rejected,s.same.rejected,s.slow.rejected,s.warnSlow.rejected)
}
fs.writeFileSync('predictions.csv',lines.join('\n'));fs.writeFileSync('predictions.json',JSON.stringify(summary,null,2));

