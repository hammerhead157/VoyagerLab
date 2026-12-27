// SI units, nominal data pitch derived from usable capacity.
const pitch=328/67000000, frames=837500;
const defaults={hub:22,thickness:12,motor:8,tension:.45,retention:.95,noise:.065,rate:21.6,write:115.2};
const profiles={nominal:{},weak:{retention:.42},noisy:{noise:.22},stress:{retention:.42,noise:.22},loose:{tension:.09},ideal:{noise:0,retention:1}};
function mechanism(f,opts={}){
 const p={...defaults,...opts},h=p.hub*.001,t=p.thickness*1e-6,r=.01;
 const spool=l=>{
  const R=Math.sqrt(h*h+l*t/Math.PI),mass=1400*.0127*l*t;
  return {R,J:2e-5+mass*(R*R+h*h)/2}
 };
 const a=spool(328*(1-f)),b=spool(328*f);
 const M=p.motor*1e-6/(r*r)+a.J/a.R**2+b.J/b.R**2;
 // Equivalent belt force with speed feedback, viscous drag and torque limit.
 function servo(rate){
  const target=rate*1000*pitch,dt=.001;
  let speed=0,tension=p.tension,seconds=0,peak=0;
  for(let i=0;i<1500;i++){
   const force=Math.min(.012/r,5*(target-speed)+.08*target);
   let acc=(force-.08*speed)/M;
   speed+=dt*acc;
   tension+=(p.tension+.5*acc*b.J/b.R**2-tension)*dt/.02;
   peak=Math.max(peak,tension);
   if(!seconds&&speed>=target*.99)seconds=(i+1)*dt;
   if(i===399)var at400=speed/target;
  }
  return {target,speed,tension,peak,seconds,at400}
 }
 const wr=servo(p.write),rd=servo(p.rate);
 // Residual phase after clock recovery, and normalized head contact.
 const contact=Math.min(1,Math.sqrt(rd.tension/.45));
 const lag=Math.min(.44,Math.abs(wr.at400-rd.at400)*3+.15*Math.abs(1-rd.tension/.45));
 return {a,b,M,wr,rd,lag,amp:contact*p.retention*Math.min(1,wr.at400),noise:p.noise,ratioA:.035/a.R,ratioB:.035/b.R}
}
const normals=Float64Array.from({length:65536},(_,i)=>{
 let p=(i+.5)/65536,t=Math.sqrt(-2*Math.log(Math.min(p,1-p)));
 return (p<.5?-1:1)*(t-(2.515517+.802853*t+.010328*t*t)/(1+1.432788*t+.189269*t*t+.001308*t*t*t))
});
function sense(cells,m,seed){
 const out=new Int8Array(160);
 let s=(seed^0x987abcd)>>>0;
 s=Math.imul(s^(s>>>16),0x7feb352d);s=Math.imul(s^(s>>>15),0x846ca68b);s=(s^(s>>>16))||1;
 const mix=.045+m.lag;
 for(let i=0;i<160;i++){
  s^=s<<13;s^=s>>>17;s^=s<<5;
  const y=m.amp*((1-mix)*cells[i]+mix*(cells[i-1]??cells[i]))+m.noise*normals[s&65535];
  out[i]=y>=0?1:-1
 }
 return out
}
if(typeof module!=='undefined')module.exports={pitch,frames,defaults,profiles,mechanism,sense};
