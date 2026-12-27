const normals=Float64Array.from({length:65536},(_,i)=>{
 let p=(i+.5)/65536,t=Math.sqrt(-2*Math.log(Math.min(p,1-p)));
 return (p<.5?-1:1)*(t-(2.515517+.802853*t+.010328*t*t)/(1+1.432788*t+.189269*t*t+.001308*t*t*t))
});
function voltage(cells,m,seed,out){
 let s=(seed^0x987abcd)>>>0;
 s=Math.imul(s^(s>>>16),0x7feb352d);s=Math.imul(s^(s>>>15),0x846ca68b);s=(s^(s>>>16))||1;
 const mix=.045+m.lag;
 for(let i=0;i<176;i++){
  s^=s<<13;s^=s>>>17;s^=s<<5;
  out[i]=m.amp*((1-mix)*cells[i]+mix*(cells[i-1]??cells[i]))+m.noise*normals[s&65535]
 }
 return out
}

module.exports=voltage;
