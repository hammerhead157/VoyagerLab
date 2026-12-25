"""Independent audit. Does not import trace, model, verify or the native library."""
from inspect36 import image,execute,HERE,LABELS
import numpy as np
import hashlib,json
def verify(ok):
    if not ok:raise ValueError('independent audit failed')
def digest(data):return hashlib.sha256(data).hexdigest()
def read(p):return json.loads((HERE/p).read_text())

def gen(seed,n,level):
    # Match the published PCG64 draw order. Recreate signals using integer arithmetic.
    g=np.random.Generator(np.random.PCG64(seed))
    rows=5*n
    base=g.integers(70,186,(rows,1))
    e=g.integers(-2-level,3+level,(rows,8))
    sign=2*g.integers(0,2,(rows,1))-1
    height=g.integers(max(16-4*level,5),53,(rows,1))*sign
    pivot=g.integers(1,7,(rows,1))
    data=base+e
    for t in range(8):
        data[n:2*n,t]+=((height[n:2*n,0]*t+3)//7)
        data[2*n:3*n,t]+=np.where(pivot[2*n:3*n,0]<=t,height[2*n:3*n,0],0)
        data[3*n:4*n,t]+=np.where(pivot[3*n:4*n,0]==t,height[3*n:4*n,0],0)
        data[4*n:,t]=base[4*n:,0]
    return data.astype('u1'),np.arange(rows)//n

def translate(seed):
    g=np.random.Generator(np.random.PCG64(seed))
    src,_=gen(seed,512,1)
    rows=[]
    for k in range(5):
        seen=set()
        for r in src[k*512:(k+1)*512]:
            dx=[int(t)-int(r[0]) for t in r]
            choices=[a for a in range(256) if (a<64 or a>=192) and a>=-min(dx) and a<=255-max(dx)]
            idx=len(seen) if k==4 else g.integers(len(choices))
            sample=bytes(choices[idx]+d for d in dx)
            if sample not in seen:rows.append(sample);seen.add(sample)
            if len(seen)==128: break
    verify(len(set(rows))==640)
    return np.frombuffer(b''.join(rows),dtype='u1').reshape(640,8),np.arange(640)//128

def scalar(x):
    x=bytes(x)
    span=min(127,max(x)-min(x))
    net=min(127,abs(x[7]-x[0]))
    peak=min(127,max(abs(a-b) for a,b in zip(x,x[1:])))
    v=32 if span else 0
    scores=[v-span-net-peak,span+net-peak,net+peak,span-net+peak,32-v]
    best=max(scores)
    return scores,scores.index(best) if scores.count(best)==1 else 5

def main():
    lock=read('freeze.json'); report=read('results.json')
    verify(digest((HERE/'freeze.json').read_bytes())==report['lock'])
    for path,h in lock['sha256'].items():verify(digest((HERE/path).read_bytes())==h)
    machines={k:image(k) for k in report['word_budget']}
    for k,(bits,code,mem,pc) in machines.items():
        b=report['word_budget'][k]
        verify(len(code)==b['code'] and len(mem)==b['model'] and b['total']==len(code)+len(mem)+26)
    earlier=read('../results/measurements.json')
    verify(earlier['sha256']==lock['baseline'])
    known=set()
    for i,n in enumerate((1000,500,500,1000,1000)):
        x,y=gen(6300+i,n,int(i in (2,4)))
        known.update(map(bytes,x))
        if i>0:
            good=sum(scalar(r)[1]==label for r,label in zip(x,y))
            field=['','clean','stress','clean','shift'][i]
            expected=earlier['winner'][field] if i<3 else earlier[field]['accuracy']
            verify(good/len(x)==expected)
    outcome={'historical_splits_verified':4,'cohorts':{}}
    checked=0
    for i,k in enumerate(('0','1','2','3','disjoint','uniform')):
        seed=lock['seeds'][i]
        if i<4:x,y=gen(seed,10000,i)
        elif i==4:x,y=translate(seed)
        else:x,y=np.random.Generator(np.random.PCG64(seed)).integers(256,size=(20000,8),dtype='u1'),None
        row=report['cohorts'][k]
        verify(digest(x.tobytes()+(b'' if y is None else y.astype('u1').tobytes()))==row['data_digest'])
        cm=[[0]*6 for _ in range(5)]
        pred=bytearray();hits=0;unique=set()
        for j,sample in enumerate(x):
            a=bytes(sample)
            hits+=a in known; unique.add(a)
            scores,p=scalar(a);pred.append(p)
            if y is not None:cm[y[j]][p]+=1
            if j%499==0 or k=='disjoint':
                for name,m in machines.items():
                    z=execute(m,list(a))
                    verify(z['scores']==scores and z['label']==LABELS[p])
                    b=row['instructions'][name]
                    verify(b['min_steps']<=z['instructions']<=b['max_steps'])
                    checked+=1
        verify(digest(pred)==row['prediction_digest'] and pred.count(5)==row['ties'])
        if y is not None:verify(cm==row['confusion'] and sum(cm[d][d] for d in range(5))==row['correct'])
        if i==4:verify(hits==0 and len(unique)==640)
        outcome['cohorts'][k]={'matches_original_five_splits':hits,'unique_inputs':len(unique),'verified_predictions':len(x)}
    for m in machines.values():
        for mask in range(255):verify(execute(m,list(range(8)),mask)['label']=='unknown')
    outcome.update(python_vm_rechecks=checked,independent_decisions=sum(c['n'] for c in report['cohorts'].values()),errors=0)
    print(json.dumps(outcome,indent=2))
    p=HERE/'audit.json'
    if p.exists():verify(read('audit.json')==outcome)
    else:p.write_text(json.dumps(outcome,indent=2)+'\n',encoding='ascii')
if __name__=='__main__':main()
