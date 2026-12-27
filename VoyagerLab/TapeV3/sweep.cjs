process.chdir(__dirname);
const fs=require('fs'),T=require('../TapeV2/tape.js'),{mechanism,sense}=require('./physics.js'),assert=require('assert/strict');
const data=require('../ArchiveDrive/windows.json').filter(x=>x.fine.mask===255).map(x=>{const w=T.writer(x.fine.data);w.advance(160);return [x.fine.data,w.cells]});
const rows=['condition,position,diam_A_mm,diam_B_mm,write99_ms,peak_N,wrong,erased,rejected,accepted_bad'];
for(let [key,p] of Object.entries({reference:{},motor80:{motor:80},hub35:{hub:35},thin:{thickness:8},slack:{tension:.09},weak:{retention:.42},noise:{noise:.22},stress:{retention:.42,noise:.22}})){
 for(let f of [0,.5,1]){
 const m=mechanism(f,p);let wrong=0,lost=0,reject=0,bad=0;
 assert(Math.abs(m.a.R**2+m.b.R**2-2*((p.hub||22)/1000)**2-328*(p.thickness||12)*1e-6/Math.PI)<1e-12);
 assert(m.wr.seconds>0&&m.rd.seconds>0);
 data.forEach(([x,c],i)=>{let r=T.reader(sense(c,m,i));r.advance(160);const y=r.finish(),v=T.count(x,y);wrong+=v.errors;lost+=v.erasures;reject+=+!y.ok;bad+=+(y.ok&&(v.errors+v.erasures>0||y.mask!==255))});
 rows.push([key,f,m.a.R*2000,m.b.R*2000,m.wr.seconds*1000,m.wr.peak,wrong,lost,reject,bad].join(','))
 }}
fs.writeFileSync('sweep.csv',rows.join('\n'));console.log(rows.filter(a=>a.includes(',0.5,')))
