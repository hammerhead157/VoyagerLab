"""Read-only verification of frozen programs, plus the branch-only 89-word candidate."""
from baseline import *
from shape import reference,build
from collections import Counter
from inspect36 import LABELS
from audit import scalar,gen
import csv
lock=read(P/'shape-lock.json')
assert sha(P/'shape.py')==lock['source'] and sha(P/'shape18.rom')==lock['rom']
assert struct.pack('<63H',*build()[1])==(P/'shape18.rom').read_bytes()
assert sha(D/'direct-lock.json')==read(D/'results-direct.json')['lock']
three=verify()
four=read(P/'four.json')
orig=read(A/'windows.json')
assert len(three['batch'])==len(four['batch']) and not four['remote'] and not four['errors']
machines=dict(base=previous('base18'),tiny=previous('tiny18'),direct=direct(18),shape=build())
assert four['roms']==list(map(machine,machines.values()))
def run(k,x,m=255):
    z=execute(machines[k],x,m)
    if k=='shape':
        assert not z['scores'] and z['label'].title()==reference(x,m)
    elif m==255:
        scores,y=scalar(x)
        assert z['scores']==scores and z['label']==LABELS[y]
    else:assert z['label']=='unknown' and z['scores']==[]
    return dict(label=z['label'].title(),scores=z['scores'],tick=z['instructions'])
for k in machines:
    for mask in range(255):assert run(k,[0,1,3,5,7,9,12,254],mask)['label']=='Unknown'
print('mask tests passed',flush=True)
index={}
for row,old in zip(four['batch'],three['batch']):
    mode,key,tr,data,res=row
    assert row[:4]==old[:4] and all(res[k]==v for k,v in old[4].items())
    for k in machines:
        assert res[k]==run(k,data,res['mask']),(k,data,res)
    index[mode,key]=res
assert len(index)==13247 and len(orig)==10959
good=[w for w in orig if w['fine']['mask']==255]
assert len(good)==2288
def get(w,k,mode='fine'):return index[mode,w['start']][k]
def label(w,k,mode='fine'):return get(w,k,mode)['label']
def flip(w,k):return label(w,k)!=label(w,k,'coarse')
def turns(ws,k):return sum(flip(w,k) for w in ws)
def stats(ws,k):
    return dict(n=len(ws),changed=turns(ws,k),**{mode:dict(counts=dict(Counter(label(w,k,mode) for w in ws)),mean=mean(get(w,k,mode)['tick'] for w in ws),max=max(get(w,k,mode)['tick'] for w in ws)) for mode in ('fine','coarse')})
report={'blocks':len(orig),'complete':len(good),'gaps':len(orig)-len(good),'verified_results':4*len(index),'mask_tests':4*255,
        'programs':{k:dict(**stats(good,k),code=len(m[1]),model=len(m[2]),total=len(m[1])+len(m[2])+26) for k,m in machines.items()},
        'by_year':{},'by_coarse_span':{},'paired':dict(Counter(('changed' if flip(w,'direct') else 'stable')+' to '+('changed' if flip(w,'shape') else 'stable') for w in good)),
        'different_fine_labels':sum(label(w,'shape')!=label(w,'direct') for w in good)}
def compare(ws):return dict(n=len(ws),direct=turns(ws,'direct'),shape=turns(ws,'shape'))
for y in sorted(set(w['start'][:4] for w in good)):
    report['by_year'][y]=compare([w for w in good if w['start'].startswith(y)])
for lo,hi in ((0,0),(1,2),(3,7),(8,255)):
    report['by_coarse_span'][str(lo)+'-'+str(hi)]=compare([w for w in good if lo<=max(w['coarse']['data'])<=hi])
print(json.dumps(report),flush=True)
with (P/'Archive-comparison.csv').open('w',newline='') as f:
    out=csv.writer(f)
    out.writerow(['start','encoding','track','mask_hex','step_pT','source_pT_missing_X','readback_bytes']+[k+'_'+field for k in machines for field in ['label','instructions']]+['shared_original_scores'])
    by_time={w['start']:w for w in orig}
    for mode,key,tr,data,res in four['batch']:
        w=by_time[key]
        assert res['mask']==w[mode]['mask'] and data==w[mode]['data']
        out.writerow([key,mode,tr,'%02X'%res['mask'],w[mode]['step'],' '.join(str(v) if v!=None else 'X' for v in w['pT']),' '.join(map(str,data))]+[res[k][field] for k in machines for field in ('label','tick')]+[' '.join(map(str,res['base']['scores']))])
# Exact gain tests on every nonconstant fine byte window that admits doubling.
inrange=[w for w in good if 0<max(w['fine']['data'])<=127]
report['gain']={}
for k in ('direct','shape'):
    def changed(transform):
        return sum(run(k,transform(w['fine']['data']))['label']!=label(w,k) for w in inrange)
    report['gain'][k]=dict(n=len(inrange),double_plus_one=changed(lambda a:[2*v+1 for v in a]),reflection=changed(lambda a:[255-2*v for v in a]))
assert report['gain']['shape']['double_plus_one']==report['gain']['shape']['reflection']==0
# Fresh PCG stream, no guarantees of unique bytes. Same labels under a change of gain.
x,y=gen(lock['holdout_seed'],lock['n_per_class'],lock['level'])
report['synthetic']={}
for name,transform in [('native',lambda x:x),('gain3',lambda x:[3*(v-min(x))+8 for v in x]),('half',lambda x:[(v+1)//2 for v in x]),('quarter',lambda x:[(v+2)//4 for v in x])]:
    conf={k:[[0]*6 for _ in range(5)] for k in ('direct','shape')}
    for row,target in zip(x,y):
        data=transform(list(map(int,row)))
        for k in conf:
            z=run(k,data)
            conf[k][int(target)][LABELS.index(z['label'].lower())]+=1
    report['synthetic'][name]={k:dict(n=len(x),correct=sum(a[i] for i,a in enumerate(matrix)),confusion=matrix) for k,matrix in conf.items()}
assert report['synthetic']['native']['shape']==report['synthetic']['gain3']['shape']
print('gain',report['gain'])
for mode,res in report['synthetic'].items():print(mode,{k:v['correct'] for k,v in res.items()})
(P/'comparison.json').write_text(json.dumps(report,indent=2))

