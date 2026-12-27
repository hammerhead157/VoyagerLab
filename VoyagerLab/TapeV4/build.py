from pathlib import Path
s=Path('../TapeV3/Voyager-Tape-V3.html').read_text(encoding='utf8')
ch=Path('channel.cjs').read_text(encoding='utf-8-sig')
js=ch[ch.index('function voltage'):ch.index('function write(')]+ch[ch.index('function rescue'):ch.index('module.exports.rescue')]
def edit(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
edit('Tape V3','Tape V4')
edit('<title>V3','<title>V4')
edit('<div id="physics">','''<div id="physics"><div class="row"><strong>Recovery</strong><select id="policy" aria-label="Read policy"><option value="v3">V3 · One pass</option><option value="same">V4 · Same speed</option><option value="slow" selected>V4 · Slow retries</option></select></div><p id="trial" style="color:var(--ice);font:13px/1.5 var(--mono)">Select Weak + noisy. Run full test. Compare policies with Play.</p><div class="muted">Retries use CRC and paired-cell voltages. Review the first-pass result here and final bytes below. Changing speed alone may not help.</div><hr style="border:0;border-top:1px solid var(--edge)">''')
edit("const expected=Array", """const Recovery=(()=>{
 const T=Tape;
"""+js+"""
 return (c,m,n,f)=>{
 const policy=$('policy').value;
 let {r,weak}=first(c,m,n),initial=r.ok,passes=1;
 const opts={};for(const id of controls)opts[id]=+$(id).value;
 opts.noise/=100;opts.retention/=100;const selectedRate=opts.rate;opts.rate=7.2;
 const retry=policy==='slow'?mechanism(opts.fill/100,opts):m;
 if(!initial&&policy!=='v3'&&!f){
  r=combine(c,retry,n);passes=3;
  if(!r.ok){const t=rescue(c,retry,n);r=t.r;passes=t.passes}
 }
 $('trial').textContent=f?'V2 fixed fault test · retries disabled':('First '+(initial?'passed':'rejected')+' · '+weak+' weak cells · '+passes+' read(s) · final '+(r.ok?'passed':'rejected')+(passes>1?' · retries at '+(policy==='slow'?7.2:selectedRate)+' kbps':''));
 return T.reader(hard.slice(),f)
 }
})();
const expected=Array""")
edit('Tape.reader(sense(tracks[track].cells,mech,+$(\'seed\').value),job.drop)',"Recovery(tracks[track].cells,mech,+$('seed').value,job.drop)")
edit("for(let k of [...controls,'scenario'])","for(let k of [...controls,'scenario','policy'])")
edit('Transport V3','Transport V4')
edit('Run full test under Nominal','Retries are computed within one playback animation. Fresh deterministic noise is sampled per retry. The 89-word program still labels the science bytes. Its forecasting test runs separately on histories of weak-cell counts. Run full test under Nominal')
Path('Voyager-Tape-V4.html').write_text(s,encoding='utf8')
test=Path('../TapeV3/test.cjs').read_text(encoding='utf-8-sig').replace('Tape-V3','Tape-V4').replace("for(const name of ['stress','nominal'])","await p.selectOption('#policy','v3');for(const name of ['stress','nominal'])")
test=test.replace(' }finally{',""" await p.selectOption('#scenario','stress');
 for(const k of ['same','slow']){
 await p.selectOption('#policy',k);await p.click('#play');await p.waitForFunction(()=>!job);
 let r=await p.evaluate(()=>[result.mask,read,$('trial').textContent]);console.log(r);
 assert(r[2].includes(k==='same'?'21.6 kbps':'7.2 kbps'));assert.equal(r[0],255);assert.deepEqual(r[1],[11,4,1,1,0,11,9,12])
 }
 assert.deepEqual(errors,[])
 }finally{""")
Path('test.cjs').write_text(test,encoding='utf8')
