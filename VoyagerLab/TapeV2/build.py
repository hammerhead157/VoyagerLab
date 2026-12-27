from pathlib import Path
s=Path('template.html').read_text(encoding='utf8')
def sub(a,b):
 global s
 assert a in s,a
 s=s.replace(a,b)
sub("const expected=Array",Path('tape.js').read_text(encoding='utf-8-sig')+"""
let audit=null;
function cells(){
 const a=job?.head?.cells??tracks[track]?.cells;
 const c=$('media').getContext('2d');
 c.clearRect(0,0,960,36);
 for(let i=0;i<160;i++){
  c.fillStyle=!a?.[i]?'#31414c':i>=144?'#e7a35b':i>=128?'#a799ee':'#71dbcf';
  c.fillRect(i*6,a?.[i]>0?2:19,5,14)
 }
 c.fillStyle='#fff';c.fillRect(Math.min(957,travel*960),0,3,36)
}
const expected=Array""")
sub('Readback QA','Tape V2')
sub('Playback dropout','Read fault')
sub('<option value="0">Off</option>', '<option value="0">Clean</option><option value="9">One bit flipped</option><option value="10">Six-bit burst</option><option value="11">Head slips one cell</option>')
sub("new Option('Sample '+","new Option('Erase sample '+")
sub('<div class="strip" id="strip">','''<canvas id="media" width="960" height="36" style="width:100%;height:29px;margin-top:10px" aria-label="Recorded magnetic states"></canvas>
<div class="muted">160 cells · Data in teal · Validity in violet · CRC in amber</div>
<div class="strip" id="strip">''')
sub("function refresh(){","function refresh(){cells();")
sub("mode=job.actions.shift();","mode=job.actions.shift();job.head=mode==='Recording'?Tape.writer(job.data):mode==='Playing'?Tape.reader(tracks[track].cells,job.drop):null;")
sub(" const newPos=", " if(job.head)job.head.advance(Math.floor(travel*160));cells();\n const newPos=")
sub("read=tracks[track].data.slice(0,pos).map((v,i)=>i+1===job.drop?null:v)","read=Array.from(job.head.frame.slice(0,Math.min(8,job.head.pos>>4)),(v,i)=>job.head.lost[i]?null:v)")
sub("tracks[track]={data:job.data.slice(),name:job.name}","tracks[track]={cells:job.head.cells.slice(),name:job.name}")
sub("if(mode==='Playing')result=decode(read);","""if(mode==='Playing'){
 const r=job.head.finish();
 audit={...Tape.count(expected[track],r),ok:r.ok&&r.mask===255};
 result=decode(audit.ok&&!audit.errors&&!audit.erasures?read:Array(8).fill(null))
}""")
i=s.index(' if(result){',s.index('function refresh'));j=s.index("$('note').textContent=result?",i)
s=s[:i]+""" if(result){
 msg=(audit.ok?'CRC passed':'Frame rejected')+' · '+audit.errors+' wrong bits · '+audit.erasures+' erased bits. '+(result.mask===255?'64/64 verified.':'Classifiers blocked.');
 }
"""+s[j:]
sub('compare both models','compare all four models')
i=s.index('<dialog');j=s.index('<form method="dialog">',i)
s=s[:i]+"""<dialog id="guide"><h2>Magnetic tape test</h2><p>Run full test writes eight encoded bytes, a validity byte and a CRC byte to the selected track. The head samples two cells per bit. The strip shows recorded polarity. The white marker tracks transport position.</p><p>Choose a read fault and press Play. The one-bit fault reverses both cells of bit 25. The burst reverses six bits. Slip offsets the head by one cell for 48 cells. Erasure removes a byte. Choose Clean and play again for recovery. Stop cancels a partial write.</p><p>The CRC checks the frame. A separate reference checks all 64 data bits. Both checks gate classification. The coding and mechanics are experimental. The archive contains hourly magnetic field measurements. Other presets are synthetic. Reloading clears all tracks.</p>"""+s[j:]
assert 'tracks[track].data' not in s
Path('Voyager-Tape-V2.html').write_text(s,encoding='utf8')
