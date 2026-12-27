from pathlib import Path
import json,struct
s=Path('../TapeV4/Voyager-Tape-V4.html').read_text('utf8')
rom=json.dumps(struct.unpack('<28H',Path('watch43.rom').read_bytes()))
v=Path('voltage.cjs').read_text().replace('module.exports=voltage;','return voltage;')
js=Path('engine.js').read_text()+f'\nconst V6=makeV6(Tape.crc,(()=>{{{v}}})(),{rom});\n'+"""
const recentWeak=[];
let previousReject=false;
function Recovery(c,m,n,f){
 const policy=$('policy').value;
 const opts={};for(const id of controls)opts[id]=+$(id).value;
 opts.noise/=100;opts.retention/=100;opts.rate=7.2;
 const alertText=recentWeak.length<8?'Warmup '+recentWeak.length+'/8':V6.watch(recentWeak,previousReject)?'Warning':'Low risk';
 const r=V6.recover(c,m,n,policy==='v3'||f?1:7,f,policy==='slow'?mechanism(opts.fill/100,opts):m);
 $('trial').textContent='Watch 43 forecast · '+alertText;
 return {pos:0,frame:r.bytes,lost:r.lost,advance(k){this.pos=k},finish(){
 recentWeak.push(r.weak);if(recentWeak.length>8)recentWeak.shift();
 previousReject=!r.first.ok;
 $('trial').textContent+=' · '+r.passes+' pass(es) · '+(r.ok?r.changed?'ECC repaired':'Verified':'Rejected');
 return r
 }}
}
"""
s=s[:s.index('const Recovery=')]+js+s[s.index('const expected=Array'):]
a=s.index('function cells()')
b=s.index('// SI units',a)
s=s[:a]+s[a:b].replace('960','1056').replace('957','1053').replace('<160','<176').replace('i>=144', "i>=160?'#f494ae':i>=144")+s[b:]
for old,new in [('Tape V4','Tape V6'),('Transport V4','Transport V6'),('V4 ·','V6 ·'),('V4 |','V6 |'),('V3 · One pass','V6 · One pass'),('width="960"','width="1056"'),('160 cells','176 cells · ECC in pink'),('Tape.writer(job.data)','V6.writer(job.data)'),('travel*160','travel*176'),('Retries use CRC','Watch 43 uses the last eight completed plays across tracks. ECC repairs one bit. Retries use CRC')]:
 s=s.replace(old,new)
Path('Voyager-Tape-V6.html').write_text(s,'utf8')
t=Path('../TapeV4/test.cjs').read_text().split(" await p.selectOption('#policy'")[0]
Path('test.cjs').write_text(t.replace('V4','V6').replace('160','176').replace('f?0','f&&f!==9?0').replace('if(!f)','if(!f||f===9)').replace('11,0]','11,0,0,0,9]')+"""
 assert.match(await p.textContent('#trial'),/Warning|Low risk/);
 assert.match(await p.textContent('#trial'),/ECC repaired/);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
""")


