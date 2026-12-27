// Voltage output of the frozen V3 sampler with a switchable decision stage.
const T=require('../TapeV2/tape.js');
const {mechanism,profiles,frames,sense}=require('../TapeV3/physics.js');
const normals=Float64Array.from({length:65536},(_,i)=>{
 let p=(i+.5)/65536,t=Math.sqrt(-2*Math.log(Math.min(p,1-p)));
 return (p<.5?-1:1)*(t-(2.515517+.802853*t+.010328*t*t)/(1+1.432788*t+.189269*t*t+.001308*t*t*t))
});
function voltage(cells,m,seed,out){
 let s=(seed^0x987abcd)>>>0;
 s=Math.imul(s^(s>>>16),0x7feb352d);s=Math.imul(s^(s>>>15),0x846ca68b);s=(s^(s>>>16))||1;
 const mix=.045+m.lag;
 for(let i=0;i<160;i++){
  s^=s<<13;s^=s>>>17;s^=s<<5;
  out[i]=m.amp*((1-mix)*cells[i]+mix*(cells[i-1]??cells[i]))+m.noise*normals[s&65535]
 }
 return out
}
function decode(v){
 let r=T.reader(v);r.advance(160);return r.finish()
}
const hard=new Int8Array(160),a=new Float64Array(160),b=a.slice(),d=a.slice();
function first(c,m,n){
 voltage(c,m,n,a);let weak=0;
 for(let i=0;i<160;i++){hard[i]=a[i]>=0?1:-1;if(Math.abs(a[i])<.22)weak++}
 return {r:decode(hard),weak}
}
function combine(c,m,n,repeat=false){
 voltage(c,m,repeat?n:n+10000000,b);voltage(c,m,repeat?n:n+20000000,d);
 for(let i=0;i<160;i+=2){
  const z=a[i]-a[i+1]+b[i]-b[i+1]+d[i]-d[i+1];
  hard[i]=z>=0?1:-1;hard[i+1]=-hard[i]
 }
 return decode(hard)
}
function write(x,mask){let w=T.writer(x,mask);w.advance(160);return w.cells}
function score(s,x,mask,r){
 let e=0,l=0;
 for(let i=0;i<8;i++)for(let k=1;k<256;k*=2){
  if(r.lost[i]&k)l++;else if((x[i]^r.bytes[i])&k)e++
 }
 s.blocks++;s.errors+=e;s.erasures+=l;s.rejected+=+!r.ok;s.silent+=+(r.ok&&!!(e||l||mask!==r.mask));
 s.exact+=+(r.ok&&!e&&!l&&mask===r.mask)
}
const empty=()=>({blocks:0,errors:0,erasures:0,rejected:0,silent:0,exact:0});
module.exports={T,mechanism,profiles,frames,sense,decode,first,combine,write,score,empty}

function rescue(c,m,n){
 const sums=new Float64Array(80);
 for(let j=0;j<7;j++){
  let v=j?voltage(c,m,n+j*10000000,b):a;
  for(let i=0;i<80;i++)sums[i]+=v[2*i]-v[2*i+1];
  if(j===4||j===6){
   for(let i=0;i<80;i++){hard[i*2]=sums[i]>=0?1:-1;hard[i*2+1]=-hard[i*2]}
   let r=decode(hard);if(r.ok||j===6)return {r,passes:j+1}
  }
 }
}
module.exports.rescue=rescue;
