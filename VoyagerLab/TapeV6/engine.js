// Factory shared by the bench and the offline drive.
function makeV6(crc,voltage,rom){
 function watch(hist,previous,mask=255){
  const d=hist.concat(mask,+previous),r=new Int32Array(4);
  if(d.length!==10)throw Error('history');
  let pc=0;
  while(pc<rom.length){
   const w=rom[pc++],op=w>>12,i=w>>8&15,j=w&255;
   if(i>3)throw Error('register');
   switch(op){
    case 0:r[i]=j;break;case 2:r[i]=d[j];break;case 3:r[i]=d[r[j]];break;
    case 4:r[i]+=r[j];break;case 5:r[i]-=r[j];break;
    case 12:if(!r[i])pc=j;break;case 13:if(r[i]<0)pc=j;break;
    case 14:pc=j;break;case 15:if(j===3)return r[0];if(j!==2)throw Error('EXT');r[i]--;break;
    default:throw Error('opcode')
   }
   if(Math.abs(r[i])>=131072)throw Error('overflow')
  }throw Error('bad ROM')
 }
 // Systematic shortened extended Hamming. Column 0 is the overall parity bit.
 const col=[];for(let j=1;col.length<80;j++)if(j&(j-1))col.push(j);
 col.push(1,2,4,8,16,32,64,0);
 const parity=v=>{let p=0;while(v){p^=v&1;v>>=1}return p};
 function writer(x,m=255){
  const a=[...x,m];a.push(crc(a));let syn=0,p=0;
  for(let i=0;i<80;i++)if(a[i>>3]&(128>>(i%8))){syn^=col[i];p^=1}
  let v=p^parity(syn);for(let i=0;i<7;i++)if(syn&(1<<i))v|=128>>i;a.push(v);
  return {cells:new Int8Array(176),pos:0,advance(to){while(this.pos<to){
   let k=this.pos++;this.cells[k]=(((a[k>>4]>>(7-((k>>1)&7)))&1)^(k&1))?1:-1
  }}}
 }
 function write(x,m){const w=writer(x,m);w.advance(176);return w.cells}
 function correct(c){
  let syn=0,p=0,missing=-1,many=false,changed=false;
  const a=new Uint8Array(11),lost=new Uint8Array(11);
  for(let i=0;i<88;i++){
   let v=c[2*i],bit=128>>(i%8);
   if(!v||v!==-c[2*i+1]){if(missing>=0)many=true;missing=i;lost[i>>3]|=bit}
   else if(v>0){a[i>>3]|=bit;syn^=col[i];p^=1}
  }
  const at=col.indexOf(syn);
  let ok=!many;
  if(missing>=0){
   ok=ok&&(p?syn===col[missing]:syn===0);
   if(ok){if(p)a[missing>>3]|=128>>(missing%8);lost.fill(0);changed=true}
  }else if(p&&at>=0){a[at>>3]^=128>>(at%8);changed=true}
  else if(p||syn)ok=false;
  ok=ok&&crc(a.subarray(0,9))===a[9];
  return {ok,bytes:Array.from(a.subarray(0,8)),mask:a[8],lost,changed:changed&&ok}
 }
 function recover(c,m,seed,limit=7,fault=0,slow=m){
  const v=new Float64Array(176),sum=new Float64Array(88),hard=new Int8Array(176);
  let weak=0,first;
  for(let j=0;j<limit;j++){
   voltage(c,j?slow:m,seed+10000000*j,v);
   for(let k=0;k<176;k++){
    let val=v[k+(fault===11&&k>=48&&k<96?1:0)];
    if(fault>=1&&fault<=8&&(k>>4)===fault-1)val=0;
    if(fault===9&&k>=48&&k<50||fault===10&&k>=44&&k<56)val=-val;
    if(!j&&k<160&&Math.abs(val)<.22)weak++;
    sum[k>>1]+=(k&1)?-val:val;hard[k]=Math.sign(val)
   }
   if(j%2)continue;
   if(j)for(let i=0;i<88;i++){hard[2*i]=Math.sign(sum[i]);hard[2*i+1]=-hard[2*i]}
   const r=correct(hard);
   if(!j)first=r;
   if(r.ok||j+1===limit)return {...r,first,weak,passes:j+1}
  }
 }
 return {watch,writer,write,correct,recover}
}
if(typeof module!=='undefined')module.exports=makeV6;
