import json,struct,hashlib,sys,statistics
from pathlib import Path
from inspect36 import execute,LABELS
P=Path(__file__).resolve().parent
LOCK=json.loads((P/'freeze.json').read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify_pins():
 for file in ('base16.rom','base18.rom','tiny16.rom','tiny18.rom','trace36.bin'):
  assert sha(P/file)==LOCK['sha256'][file]
 assert sha(P/'trace.vt')==LOCK['baseline']
def previous(key):
 raw=(P/(key+'.rom')).read_bytes();m=LOCK['machines'][key]
 return (m['width'],struct.unpack('<%dH'%(len(raw)//2),raw),m['words'],m['monitor'])
def compile_direct(width):
 # Pinned identical sample and clipping stage; addresses in first 35 words unchanged.
 pre=previous('base'+str(width))[1][:35]
 instructions=[];labels={}
 def e(op,r=0,k=0):instructions.append((op,r,k))
 def mark(name):labels[name]=len(pre)+len(instructions)
 # Score expressions directly from the 25 frozen coefficients, decoded independently below.
 # R12 class (1..5), R13 best score, R14 candidate, R15 scratch.
 e(0,12,1); e(0,13,0);e(0,15,255)
 for _ in range(3):e(5,13,15)
 mark('s1');e(1,14,8);e(5,14,9);e(5,14,10);e(5,14,11);e(14,0,'score')
 mark('s2');e(1,14,9);e(4,14,10);e(5,14,11);e(14,0,'score')
 mark('s3');e(1,14,10);e(4,14,11);e(14,0,'score')
 mark('s4');e(1,14,9);e(5,14,10);e(4,14,11);e(14,0,'score')
 mark('s5');e(0,14,32);e(5,14,8)
 mark('score');e(1,15,14);e(5,15,13);e(13,15,'next');e(12,15,'tie')
 e(1,13,14);e(1,0,12);e(15,0,2);e(14,0,'next')
 mark('tie');e(0,0,5)
 mark('next');e(15,12,1);e(1,15,12);e(15,15,2);e(15,15,2)
 for k in (2,3,4,5):
  e(12,15,'s'+str(k));e(15,15,2)
 e(15,0,3)
 code=tuple(pre)+tuple(op*4096+r*256+(labels[k] if isinstance(k,str) else k) for op,r,k in instructions)
 return width,code,[],labels['score']
def direct(width):
 lock=json.loads((P/'direct-lock.json').read_text());p=P/f'direct{width}.rom'
 assert sha(p)==lock['sha256'][p.name]
 raw=p.read_bytes();return width,struct.unpack('<%dH'%(len(raw)//2),raw),[],lock['monitor'][str(width)]
def freeze():
 verify_pins()
 assert not (P/'direct-lock.json').exists()
 # Verify coefficient order by independently reading original packed 2-bit model fields.
 n=int.from_bytes((P/'trace.vt').read_bytes()[6:],'little')
 w=[[((n>>(2*(5*r+c)))&3)-1 for c in range(5)] for r in range(5)]
 assert w==[[0,1,-1,-1,-1],[0,0,1,1,-1],[0,0,0,1,1],[0,0,1,-1,1],[1,-1,0,0,0]],w
 monitors={}
 for width in (16,18):
  _,code,_,mon=compile_direct(width);p=P/f'direct{width}.rom'
  p.write_bytes(struct.pack('<%dH'%len(code),*code));monitors[str(width)]=mon
 import secrets
 names=['direct.py','inspect36.py','audit.py','freeze.json','trace.vt','base16.rom','base18.rom','tiny16.rom','tiny18.rom','trace36.bin','direct16.rom','direct18.rom']
 # Fresh entropy after code and ROM lock. No model fitting.
 lock={'sha256':{x:sha(P/x) for x in names},'monitor':monitors,'seeds':[secrets.randbits(128) for _ in range(2)],'n_per_class':1000,'uniform_n':1000,'test_rule':'exact score and label equality on new stress1 + uniform; reject all 255 incomplete masks'}
 (P/'direct-lock.json').write_text(json.dumps(lock,indent=2)+'\n')
 print('Frozen',sha(P/'direct-lock.json'))
def test():
 import numpy as np
 from audit import gen,translate,scalar
 verify_pins();lock=json.loads((P/'direct-lock.json').read_text())
 for f,h in lock['sha256'].items():assert sha(P/f)==h,f
 machines={k:previous(k) for k in ('base16','base18','tiny16','tiny18')}
 machines.update({f'direct{w}':direct(w) for w in (16,18)})
 known=set()
 for i,n in enumerate((1000,500,500,1000,1000)):known.update(map(bytes,gen(6300+i,n,int(i in (2,4)))[0]))
 for i,seed in enumerate(LOCK['seeds']):
  if i<4:old=gen(seed,10000,i)[0]
  elif i==4:old=translate(seed)[0]
  else:old=np.random.Generator(np.random.PCG64(seed)).integers(256,size=(20000,8),dtype='u1')
  known.update(map(bytes,old))
 x,y=gen(lock['seeds'][0],lock['n_per_class'],1)
 u=np.random.Generator(np.random.PCG64(lock['seeds'][1])).integers(256,size=(lock['uniform_n'],8),dtype='u1')
 results={}
 for name,rows,labels in [('stress1',x,y),('uniform',u,None)]:
  steps={k:[] for k in machines};correct=0;strict_total=0;strict_correct=0;seen=set();mismatch=0
  for i,row in enumerate(rows):
   b=bytes(row);s,p=scalar(b)
   for k,m in machines.items():
    z=execute(m,list(b));assert z['scores']==s and z['label']==LABELS[p],(k,b,z,s,p)
    steps[k].append(z['instructions'])
   if labels is not None:correct+=p==labels[i]
   if b not in known and b not in seen:
    strict_total+=1
    if labels is not None:strict_correct+=p==labels[i]
   seen.add(b)
  results[name]={'n':len(rows),'correct':int(correct) if labels is not None else None,
  'strict_unseen_unique_n':strict_total,'strict_correct':int(strict_correct) if labels is not None else None,
  'digest':hashlib.sha256(rows.tobytes()+(labels.astype('u1').tobytes() if labels is not None else b'')).hexdigest(),
  'mean_steps':{k:statistics.mean(v) for k,v in steps.items()},'max_steps':{k:max(v) for k,v in steps.items()}}
 for mask in range(255):
  for k,m in machines.items():assert execute(m,list(range(8)),mask)['label']=='unknown'
 budget={k:{'code':len(m[1]),'model':len(m[2]),'input':9,'reg_pc':17,'total':len(m[1])+len(m[2])+26} for k,m in machines.items()}
 out={'lock':sha(P/'direct-lock.json'),'cohorts':results,'budget':budget,'mask_checks':255*6,'score_or_decision_mismatches':0}
 (P/'results-direct.json').write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps(out,indent=2))
if __name__=='__main__':
 if sys.argv[1:]==['freeze']:freeze()
 elif sys.argv[1:]==['test']:test()
 else:sys.exit('python direct.py freeze | test')
