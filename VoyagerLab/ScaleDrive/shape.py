"""Ratio-based five-way shape classifier for the lab ISA. No scale metadata."""
import struct,hashlib,json,secrets
from pathlib import Path
P=Path(__file__).resolve().parent
def build():
    code=[];labels={}
    def op(o,r=0,k=0):code.append((o,r,k))
    def mark(s):labels[s]=len(code)
    # R0 result. Accept a block only if all eight bits of the mask are set.
    op(0,0,5);op(2,15,8);op(0,1,255);op(5,15,1);op(12,15,'init');op(15,0,3)
    mark('init')
    op(2,1,0);op(1,2,1);op(1,3,1);op(0,4,1);op(0,5,8)
    for r in (8,9,10,11):op(0,r,0)
    mark('loop')
    op(3,6,4);op(6,1,6);op(7,2,6) # min and max
    op(1,7,6);op(5,7,3);op(1,3,6) # delta and last sample
    op(1,12,4);op(15,12,2);op(12,12,'first')
    op(5,8,7);op(15,8,0);op(7,11,8) # peak second difference Q
    mark('first')
    op(1,8,7);op(15,7,0);op(4,9,7);op(7,10,7) # total movement T, peak jump P
    op(15,4,1);op(1,15,4);op(5,15,5);op(13,15,'loop')
    op(5,2,1);op(0,0,4);op(12,2,'done') # span S = 0
    op(10,9,1);op(1,12,11);op(10,12,1);op(4,12,11) # 2T, 3Q
    op(1,14,2);op(10,14,2);op(7,14,9);op(5,14,12) # max(4S,2T) - 3Q
    op(0,0,3);op(13,14,'done') # dominant reversal
    op(2,13,0);op(5,13,3);op(15,13,0);op(1,14,13);op(10,14,2);op(4,14,13)
    op(5,14,9);op(0,0,0);op(13,14,'done') # 5D < 2T
    op(10,10,1);op(5,2,10);op(0,0,2);op(13,2,'done') # S < 2P
    op(0,0,1)
    mark('done');op(15,0,3)
    rom=tuple(o*4096+r*256+(labels[k] if isinstance(k,str) else k) for o,r,k in code)
    return 18,rom,[],-1  # branch decisions, no score vector
def reference(x,mask=255):
    if mask!=255:return 'Unknown'
    S=max(x)-min(x)
    if S==0:return 'Frozen'
    v=[b-a for a,b in zip(x,x[1:])]
    T=sum(map(abs,v));P=max(map(abs,v));D=abs(x[7]-x[0])
    Q=max(abs(a-b) for a,b in zip(v,v[1:]))
    if 3*Q>max(2*T,4*S):return 'Spike'
    if 5*D<2*T:return 'Steady'
    return 'Step' if 2*P>S else 'Ramp'
if __name__=='__main__':
    _,rom,_,_=build()
    p=P/'shape18.rom'
    raw=struct.pack('<%dH'%len(rom),*rom)
    digest=hashlib.sha256(raw).hexdigest()
    f=P/'shape-lock.json'
    if not f.exists():
        p.write_bytes(raw)
        f.write_text(json.dumps(dict(rom=digest,source=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            development_seed=72021,holdout_seed=secrets.randbits(128),n_per_class=1000,level=1,
            tests=['original synthetic','gain x3','rounded division by 2 and 4','archive pairs','exact affine transform','all missing masks']),indent=2))
    assert p.read_bytes()==raw and json.loads(f.read_text())['rom']==digest
    print(len(rom),'code words + 26 =',len(rom)+26,digest)

