"""Extend a copy of the archive viewer. All four programs consume the same readback."""
from prepare_run import P,A,sha
assert sha(A/'Voyager-Archive.html')=='a1b8b16ef14fbc5fa11540fd2e4ee25fd5c0fe9cd0c3f993810b86aeec316bf1'
s=(A/'Voyager-Archive.html').read_text(encoding='utf8')
def replace(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b,1)
replace('</title>','</title>')
s=s[:s.index('<title>')]+'<title>Voyager 1 | Scale comparison</title>'+s[s.index('</title>')+8:]
replace('Voyager 1 archive replay','Voyager 1 · Scale comparison')
replace('Classifier check','Playback results')
replace('<small>Sim36</small>','<small>18-bit CPU</small>')
replace('id="bsteps">Waiting</span></div></div>', '''id="bsteps">Waiting</span></div>
<div><small>Direct · 107 W</small><b id="direct">—</b><span class="muted" id="dsteps">Waiting</span></div>
<div><small>Shape · 89 W</small><b id="shape">—</b><span class="muted" id="ssteps">Waiting</span></div></div>''')
replace('</style>',''' .results{row-gap:14px}.results div:nth-child(3){border:none;padding:0}
#shape,.results div:nth-child(4) small{color:var(--gold)}
#preview{margin-top:7px;color:var(--ice)}#warning{color:var(--gold);font-size:12px;margin-top:5px}
#note{min-height:56px}#stored{overflow-wrap:anywhere}.results small{letter-spacing:.4px}
@media(max-width:820px){#ctrl{grid-template-columns:repeat(3,minmax(0,1fr))}#trackName,#pos{flex-shrink:0}.results small{font-size:11px}}
</style>''')
replace('id="preview"></div>','id="preview"></div><div id="warning"></div>')
replace('function decode(a){','Object.assign(images,'+(P/'programs.json').read_text()+');\nfunction decode(a){')
replace("base:run('base18',x,mask)","base:run('base18',x,mask),direct:run('direct18',x,mask),shape:run('shape18',x,mask)")
replace("['base','bsteps']","['base','bsteps'],['direct','dsteps'],['shape','ssteps']")
i=s.index('  const match=result.tiny');j=s.index("\n }",i)
s=s[:i]+"""  const match=[result.tiny,result.direct].every(r=>r.label===result.base.label&&String(r.scores)===String(result.base.scores));
  const exact=read.every((v,i)=>v===saved.data[i]);
  msg=!match?'Mismatch between the three original programs.':result.mask!==255?'Missing sample. All four abstained.':!exact?'Readback mismatch.':'Original three agree. Shape 89 '+(result.shape.label===result.base.label?'agrees.':'differs.')+' '+(Math.max(...read)-Math.min(...read)<=2?'Low range. Fine detail may be lost.':'');"""+s[j:]
i=s.index(' const pair=[1,10]');j=s.index(' refresh();render()',i)
s=s[:i]+""" const pair=[1,10].map(f=>decode(pts.map(p=>Math.round((p-lo)/Math.max(f,Math.ceil((Math.max(...pts)-lo)/255))))));
 $('preview').textContent='Source preview · Fine → coarse   |   Original three  '+pair[0].direct.label+' → '+pair[1].direct.label+'   |   Shape 89  '+pair[0].shape.label+' → '+pair[1].shape.label;
 $('warning').textContent=Math.max(...data)<=2?'Selected range ≤2 counts. Coarse rounding can hide real variation.':'';
"""+s[j:]
replace('through both Sim36 programs','through all four programs')
replace('both classifiers should return Unknown','all four classifiers should return Unknown')
replace('The two programs can agree and still misclassify a waveform.', '''The 13-byte, 36-bit and Direct 107 programs use the same scoring rules. Shape 89 is a separate ratio-based candidate. It has no tie rule and can disagree. The word counts include processor state and inputs. The range warning is a viewer diagnostic. All four can agree and still misclassify a waveform.''')
replace('Testing the transport','Reading the comparison')
replace("const busy=!!job,saved=tracks[track];","const busy=!!job,saved=tracks[track];$('preview').hidden=$('warning').hidden=$('preset').value!=='Archive';")
(P/'Voyager-Scale.html').write_text(s,encoding='utf8')

