process.chdir(__dirname);
const fs=require('fs'),assert=require('assert/strict'),crypto=require('crypto'),L=require('./lock.json'),C=require('../TapeV4/channel.cjs');
const raw=fs.readFileSync('watch60.rom');assert.equal(crypto.createHash('sha256').update(raw).digest('hex'),L.sha);
const src=fs.readFileSync('../TapeV3/Voyager-Tape-V3.html','utf8');
const vm=require('vm').runInNewContext(src.slice(src.indexOf('function run(key'),src.indexOf('const presets='))+';run',{images:{shape:require('../ScaleDrive/programs.json').shape18},labels:[0,1,2,3,4,5]});
function predict(h,prev,m=255){
 let pc=0,r=Array(16).fill(0),data=[...h,m,+prev];
 for(let tick=0;tick<40;tick++){
 let ins=raw.readUInt16LE(2*pc++),op=ins>>12,d=ins>>8&15,k=ins&255;
 if(op===15)return r[0];
 if(op===12||op===13){if(op===12?r[d]===0:r[d]<0)pc=k;continue}
 r[d]=[()=>k,null,()=>data[k],null,()=>r[d]+r[k],()=>r[d]-r[k]][op]();
 assert(Math.abs(r[d])<131072)
 }throw Error('limit')
}
for(let i=0;i<255;i++)assert.equal(predict(Array(8).fill(0),false,i),1)
const report={},lines=['scenario,index,history,prev,shape,mean,watch,fail,recovered,unsafe'];
function init(name){return report[name]={shape:[0,0,0,0],mean:[0,0,0,0],watch:[0,0,0,0],unsafe:0,rejected:0,recovered:0}}
function forecast(h,prev){
 let a=predict(h,prev);assert.equal(a,+(prev||h[6]+h[7]>=16||h.reduce((x,y)=>x+y)>=32));
 return {shape:+[1,2,3].includes(vm('shape',h,255).label),mean:+(h.reduce((x,y)=>x+y)>=64),watch:a}
}
function tally(s,p,y){for(let k in p)s[k][(p[k]?0:2)+(y?0:1)]++}
let old=init('development');
for(let l of fs.readFileSync('../TapeV4/predictions.csv','utf8').split('\n')){
 const v=l.split(',');if(v[0]==='varying')tally(old,forecast(v[2].split(' ').map(Number),+v[6]),+v[7])
}
const rows=require('../ArchiveDrive/windows.json').filter(w=>w.fine.mask===255);
let state=L.seed;function rnd(){state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296}
for(let name of L.scenarios){
 const s=init(name);let h=[],prev=false,m;
 for(let i=0;i<rows.length;i++){
  let p=h.length===8?forecast(h,prev):null;
  const x=rows[i].fine.data,c=C.write(x,255);
  if(i%8===0){
   let opt={};
   if(name==='stress')opt=C.profiles.stress;
   if(name==='drift')opt={retention:.69+.24*Math.cos(i*2*Math.PI/371+.7),noise:.175};
   if(name==='bursts')opt=rnd()<.25?C.profiles.stress:{};
   m=C.mechanism(i/rows.length,opt)
  }
  if(name==='random'&&rnd()<.25||name==='permanent'&&i%64<16){c[48]*=-1;c[49]*=-1}
  let n=L.seed+i+100000*L.scenarios.indexOf(name),{r,weak}=C.first(c,m,n),fail=!r.ok;
  if(fail)r=C.combine(c,m,n);
  if(!r.ok)r=C.rescue(c,m,n).r;
  const unsafe=r.ok&&(r.mask!==255||r.bytes.some((v,j)=>v!==x[j]));
  if(p){tally(s,p,fail);s.unsafe+=+unsafe;s.rejected+=+!r.ok;s.recovered+=+(fail&&r.ok&&!unsafe);
   lines.push([name,i,h.join(' '),+prev,p.shape,p.mean,p.watch,+fail,+(fail&&r.ok&&!unsafe),+unsafe].join(','));h.shift()}
  h.push(weak);prev=fail
 }
}
const x=rows[0].fine.data,y=x.slice();y[0]^=1;
const wrong=C.first(C.write(y,255),C.mechanism(.5),L.seed).r;
assert(wrong.ok&&wrong.bytes[0]!==x[0]);
fs.writeFileSync('forecast.csv',lines.join('\n'));fs.writeFileSync('results.json',JSON.stringify(report,null,2));console.log(report)
