from pathlib import Path
s=Path('../TapeV2/Voyager-Tape-V2.html').read_text(encoding='utf8')
def edit(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
edit('Tape V2','Tape V3')
edit('<title>', '<title>V3 | ')
edit('</style>','''#physics{padding:14px 18px;border-top:1px solid var(--edge);background:#101e29}
#specs{display:grid;grid-template-columns:repeat(auto-fit,minmax(136px,1fr));gap:9px}
#specs label{display:grid;font-size:12px;color:#bdcfdb;gap:3px}
#specs select,#specs input{width:100%;min-width:0;margin:0;padding:3px;accent-color:#75e7cf}
#specs output{color:#fff;font-size:11px}
#readings{font:12px/1.6 var(--mono);color:var(--ice);margin:8px 0}
#physics .row{flex-wrap:wrap}
#physics strong{color:var(--gold)}
#physics canvas{width:145px;height:72px}
</style>''')
edit('<div class="transport">','''<div id="physics"><div class="row"><strong>Transport V3</strong><span class="spacer"></span><select aria-label="Scenario" id="scenario"><option value="nominal">Nominal estimate</option><option value="weak">Weak recording</option><option value="noisy">Noisy head</option><option value="loose">Low tension</option><option value="stress">Weak + noisy</option><option value="custom">Custom</option></select></div>
<div class="row"><canvas id="packs" width="290" height="144"></canvas><div id="readings"></div></div>
<div id="specs"><label>Record · kbps<select id="write"><option>115.2</option><option>7.2</option></select></label><label>Play · kbps<select id="rate"><option>21.6</option><option>7.2</option><option>33.6</option><option>57.6</option></select></label></div>
<div class="muted">328 m · ½ inch · 8 tracks · 536 Mbit nominal. Sliders are estimates. Motion enlarged for visibility.</div></div><div class="transport">''')
edit('const expected=Array',Path('physics.js').read_text(encoding='utf-8-sig').replace('pitch','tapePitch')+"""
let mech=mechanism(.5);
const controls=['write','rate'];
for(const [id,name,a,b,step,init] of [
 ['fill','Tape position %',0,100,1,50],['hub','Hub radius mm',15,35,1,22],['thickness','Tape µm',8,25,1,12],['motor','Rotor inertia · µkg m²',2,80,1,8],['tension','Tension N',.03,.9,.01,.45],['retention','Signal retained %',10,100,1,95],['noise','Noise RMS %',0,50,.5,6.5],['seed','Noise seed',0,999,1,17]]){
 controls.push(id);const label=document.createElement('label');
 label.innerHTML=name+' <output id="v'+id+'"></output><input type="range" id="'+id+'" min="'+a+'" max="'+b+'" step="'+step+'" value="'+init+'">';
 $('specs').append(label)
}
function configure(){
 const o={};for(let k of controls){o[k]=+$(k).value;if($('v'+k))$('v'+k).textContent=o[k]}
 o.retention/=100;o.noise/=100;mech=mechanism(o.fill/100,o);
 const m=mech,mm=x=>(2000*x.R).toFixed(1);
 $('readings').innerHTML='Pack Ø '+mm(m.a)+' / '+mm(m.b)+' mm<br>Write / play '+m.wr.target.toFixed(3)+' / '+m.rd.target.toFixed(3)+' m/s<br>99% speed '+Math.round(m.wr.seconds*1000)+' / '+Math.round(m.rd.seconds*1000)+' ms<br>Peak write tension '+m.wr.peak.toFixed(3)+' N';
 const c=$('packs').getContext('2d');c.clearRect(0,0,290,144);
 for(let [x,q] of [[72,m.a],[218,m.b]])for(let [r,col] of [[68,'#344552'],[q.R*1050,'#da9257'],[o.hub*1.05,'#99b1bb'],[9,'#14212a']]){
 c.fillStyle=col;c.beginPath();c.arc(x,72,r,0,Math.PI*2);c.fill()}
 read=[];result=null;mode='Standby';refresh();render()
}
for(let id of controls)$(id).oninput=()=>{$('scenario').value='custom';configure()};
$('scenario').onchange=()=>{
 if($('scenario').value==='custom')return;
 let p={...defaults,...profiles[$('scenario').value]};
 for(let k of Object.keys(p))$(k).value=p[k]*(['noise','retention'].includes(k)?100:1);
 configure()
};
const expected=Array""")
edit("const busy=!!job,saved=tracks[track];","const busy=!!job,saved=tracks[track];for(let k of [...controls,'scenario'])$(k).disabled=busy;")
edit("Tape.reader(tracks[track].cells,job.drop)","Tape.reader(sense(tracks[track].cells,mech,+$('seed').value),job.drop)")
edit('-travel*4.8*g.ratio','-travel*4.8*g.ratio*(g.name==="Supply"?mech.ratioA:g.name==="Takeup"?mech.ratioB:1)')
edit('pos*105:1760','pos*105:Math.round(1050+1000*(mode==="Playing"?mech.rd:mech.wr).seconds+600*Math.sqrt(21.6/(mode==="Playing"?+$("rate").value:+$("write").value)))')
edit('</script></body>',"configure();</script></body>")
edit('<h2>Magnetic tape test</h2>','<h2>Transport V3</h2><p>Run full test under Nominal, then select Weak + noisy and Play. Choose Nominal and Play again. The head uses the current settings for both modeled speed ramps. Replaying reuses the stored polarity pattern. The same seed gives the same noise. The mechanical values are sensitivity experiments and do not represent measured Voyager performance.</p>')
Path('Voyager-Tape-V3.html').write_text(s,encoding='utf8')
test=Path('../TapeV2/test.cjs').read_text(encoding='utf-8-sig').replace('Voyager-Tape-V2','Voyager-Tape-V3')
test=test.replace(' }finally{',""" for(const name of ['stress','nominal']){
 await p.selectOption('#scenario',name);await p.click('#play');await p.waitForFunction(()=>!job);
 assert.equal(await p.evaluate(()=>result.mask),name==='stress'?0:255)
 }
 assert.deepEqual(errors,[]);console.log('Stress and recovery passed')
 }finally{""")
Path('test.cjs').write_text(test,encoding='utf8')

