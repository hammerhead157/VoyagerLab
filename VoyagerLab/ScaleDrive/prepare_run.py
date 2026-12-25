"""Pin source data, model binaries and drive. Generate the browser replay harness."""
import hashlib,sys,json,struct
from pathlib import Path
P=Path(__file__).resolve().parent
L=P.parent
A=L/'ArchiveDrive'
D=L/'SimDirect-20261225'
sys.path[:0]=[str(A),str(D)]
from prepare import make
from direct import direct,previous,compile_direct
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def machine(m):
    w,rom,words,monitor=m
    return dict(width=w,rom=list(rom),words=words,monitor=monitor)
def setup():
    lock=json.loads((D/'direct-lock.json').read_text())
    for n,h in lock['sha256'].items():assert sha(D/n)==h,n
    assert direct(18)==compile_direct(18)
    assert sha(A/'windows.json')=='837f3122597c26ea7c2b9c8aa5b8bb23da2ae69e6bbb4a0b617d2cfc2e5f7366'
    assert sha(A/'browser.json')=='699ce7937d7b7e498bd634325fb16617ee02d61c3d68a0c7da09efcd17696b8f'
    assert make()==json.loads((A/'windows.json').read_text())
    assert json.loads((A/'browser.json').read_text())['roms']==[machine(previous(k+'18')) for k in ('base','tiny')]
    addon={'direct18':machine(direct(18))}
    if '--shape' in sys.argv:
        from shape import build
        addon['shape18']=machine(build())
    (P/'programs.json').write_text(json.dumps(addon))
    s=(A/'bench.cjs').read_text(encoding='utf-8-sig')
    s=s.replace("readFileSync('windows.json'", "readFileSync('../ArchiveDrive/windows.json'")
    s=s.replace('const roms=await',"""const programs=JSON.parse(fs.readFileSync('programs.json','utf8'));
 const install=()=>p.evaluate(extra=>{
   Object.assign(images,extra);
   const original=decode;
   decode=a=>{
    const r=original(a);
    for(const key of Object.keys(extra))r[key.slice(0,-2)]=run(key,a.map(v=>v??0),r.mask);
    return r
   };
 },programs);
 await install();
 const roms=await""").replace('images.tiny18]','images.tiny18,...Object.keys(images).filter(k=>/^(direct|shape)18$/.test(k)).map(k=>images[k])]')
    s=s.replace('await p.reload();','await p.reload();await install();')
    s=s.replace("fs.writeFileSync('browser.json'", "fs.writeFileSync(programs.shape18?'four.json':'three.json'")
    (P/'replay.cjs').write_text(s,encoding='utf-8')
    print('Verified data and original programs.',list(addon))
if __name__=='__main__':setup()

