// A laboratory format. Eight bytes, validity byte and CRC-8, MSB first.
const Tape=(()=>{
 function crc(a){
  let c=0;
  for(let v of a){c^=v;for(let i=0;i<8;i++)c=((c<<1)^((c&128)?7:0))&255}
  return c
 }
 function writer(data,mask=255){
  let frame=[...data,mask];frame.push(crc(frame));
  return {cells:new Int8Array(160),pos:0,advance(to){
   while(this.pos<to){
    let k=this.pos++,v=(frame[k>>4]>>(7-((k>>1)&7)))&1;
    this.cells[k]=(v^(k&1))?1:-1
   }
  }}
 }
 function reader(cells,fault=0){
  // No access to encoder inputs, original mask or QA reference.
  let hi=0,frame=new Uint8Array(10),lost=new Uint8Array(10);
  return {pos:0,frame,lost,advance(to){
   while(this.pos<to){
    const k=this.pos++,idx=k>>4;
    let v=cells[k+(fault===11&&k>=48&&k<96?1:0)];
    if(fault>=1&&fault<=8&&idx===fault-1)v=0;
    if((fault===9&&k>=48&&k<50)||(fault===10&&k>=44&&k<56))v=-v;
    if(!(k&1)){hi=v;continue}
    const bit=128>>((k>>1)&7);
    if(!hi||v!==-hi)lost[idx]|=bit;
    else if(hi>0)frame[idx]|=bit
   }
  },finish(){
    if(this.pos!==160)throw Error('partial read');
    return {bytes:Array.from(frame.slice(0,8)),mask:frame[8],lost:Array.from(lost),ok:!lost.some(Boolean)&&crc(frame.slice(0,9))===frame[9]}
  }}
 }
 function count(a,b){
  let errors=0,erasures=0;
  for(let i=0;i<8;i++)for(let bit=1;bit<=128;bit*=2){
   if(b.lost[i]&bit)erasures++;
   else if((a[i]^b.bytes[i])&bit)errors++
  }
  return {errors,erasures}
 }
 return {writer,reader,count,crc}
})();
if(typeof module!=='undefined')module.exports=Tape;
