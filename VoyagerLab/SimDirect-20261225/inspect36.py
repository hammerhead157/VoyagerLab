"""Standalone Python emulator for one trace. Standard library only."""
import json,sys,hashlib,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
LABELS=['steady','ramp','step','spike','frozen','unknown']

def image(key):
    width=int(key[-2:])
    if key not in ('base16','base18','tiny16','tiny18'):raise ValueError('bad image')
    lock=json.loads((HERE/'freeze.json').read_text())
    def get(path):
        data=(HERE/path).read_bytes()
        if hashlib.sha256(data).hexdigest()!=lock['sha256'][path]:raise ValueError('changed '+path)
        return data
    raw=get('trace36.bin' if key.startswith('tiny') else '../results/trace.vt')
    code=get(key+'.rom')
    words=[]
    n=int.from_bytes(raw,'little')
    for _ in range(((36 if len(raw)==5 else 104)+width-1)//width):
        n,d=divmod(n,2**width); words.append(d)
    if n or words!=lock['machines'][key]['words']:raise ValueError('wrong words')
    return width,struct.unpack('<%dH'%(len(code)//2),code),words,lock['machines'][key]['monitor']

def execute(machine,x,valid=255):
    width,code,weights,monitor=machine
    if len(x)!=8 or any(type(t)!=int or not 0<=t<256 for t in [*x,valid]):
        raise ValueError('8 octets and a validity byte required')
    data=[*x,valid,*weights]
    mod=2**width
    def signed(a):return (a+mod//2)%mod-mod//2
    pc=0; reg=[0]*16; log=[]
    for tick in range(1,4097):
        if pc==monitor:log.append(signed(reg[14]))
        op,rest=divmod(code[pc],4096)
        rd,k=divmod(rest,256)
        pc+=1
        u=reg[rd];a=signed(u)
        if op==0:v=k
        elif op==1:v=reg[k]
        elif op==2:v=data[k]
        elif op==3:v=data[reg[k]]
        elif op==4:v=a+signed(reg[k])
        elif op==5:v=a-signed(reg[k])
        elif op==6:v=min(a,signed(reg[k]))
        elif op==7:v=max(a,signed(reg[k]))
        elif op==8:v=u&k
        elif op==9:v=u|reg[k]
        elif op==10:v=u*2**k
        elif op==11:v=u//2**k
        elif op in (12,13,14):
            if (op==12 and a==0) or (op==13 and a<0) or op==14:pc=k
            continue
        elif k==3:return dict(label=LABELS[reg[0]],scores=log,instructions=tick)
        else:v=(abs(a),a+1,a-1)[k]
        if op in (4,5,15) and v!=signed(v):raise OverflowError(pc-1)
        reg[rd]=v%mod
    raise RuntimeError('instruction limit')

if __name__=='__main__':
    if len(sys.argv) not in (9,10):sys.exit('inspect36.py x0 x1 x2 x3 x4 x5 x6 x7 [mask]')
    x=list(map(int,sys.argv[1:9]))
    mask=int(sys.argv[9],0) if len(sys.argv)==10 else 255
    print(json.dumps({key:execute(image(key),x,mask) for key in ('base16','tiny16','base18','tiny18')},indent=2))
