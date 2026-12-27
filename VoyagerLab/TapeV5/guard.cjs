process.chdir(__dirname);
const C=require('../TapeV4/channel.cjs'),crypto=require('crypto'),assert=require('assert/strict'),fs=require('fs');
const rows=require('../ArchiveDrive/windows.json').filter(w=>w.fine.mask===255);
const digest=(id,x)=>crypto.createHash('sha256').update(id).update(Buffer.from(x)).digest('hex');
const m=C.mechanism(.5),stats={};
function read(c,n){
 let {r}=C.first(c,m,n);
 if(!r.ok)r=C.combine(c,m,n);
 if(!r.ok)r=C.rescue(c,m,n).r;
 return r
}
for(let mode of ['clean','permanent','validWrong','bothBad']){
 let s=stats[mode]={primary:0,mirror:0,blocked:0,silent:0,crcPassWrong:0};
 rows.forEach(({start,fine:{data}},i)=>{
 const tag=digest(start,data),wrong=data.slice();wrong[0]^=1;
 const a=C.write(mode==='validWrong'?wrong:data,255),b=C.write(data,255);
 if(mode==='permanent'||mode==='bothBad'){a[48]*=-1;a[49]*=-1}
 if(mode==='bothBad'){b[48]*=-1;b[49]*=-1}
 let accepted=false;
 for(const [name,c,n] of [['primary',a,i],['mirror',b,i+4000]]){
  let r=read(c,n);if(!r.ok||r.mask!==255)continue;
  if(digest(start,r.bytes)!==tag){s.crcPassWrong++;continue}
  accepted=true;s[name]++;if(r.bytes.some((v,j)=>v!==data[j]))s.silent++;break
 }
 if(!accepted)s.blocked++
 });
 assert.equal(s.silent,0);assert.equal(s[mode==='bothBad'?'blocked':mode==='clean'?'primary':'mirror'],rows.length)
}
console.log(stats);fs.writeFileSync('guard.json',JSON.stringify(stats,null,2))
