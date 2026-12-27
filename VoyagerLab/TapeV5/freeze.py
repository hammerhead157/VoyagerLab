import json,struct,hashlib,secrets
from pathlib import Path
# 8 weak counts, validity mask, previous rejection flag. Default to warning.
ops=[]
def emit(op,r,k):ops.append(op*4096+256*r+k)
emit(0,0,1);emit(2,1,8);emit(0,2,255);emit(5,1,2);emit(12,1,6);emit(15,0,3)
emit(2,1,9);emit(12,1,9);emit(15,0,3)
emit(2,1,7);emit(2,2,6);emit(4,1,2);emit(0,3,16)
emit(5,1,3);emit(13,1,16);emit(15,0,3)
for i in range(6):emit(2,2,i);emit(4,1,2)
emit(5,1,3);emit(13,1,31);emit(15,0,3);emit(0,0,0);emit(15,0,3)
p=Path('lock.json')
raw=struct.pack('<33H',*ops)
assert not p.exists()
Path('watch60.rom').write_bytes(raw)
p.write_text(json.dumps(dict(sha=hashlib.sha256(raw).hexdigest(),rom=ops,seed=secrets.randbelow(8000000)+80000000,scenarios=['nominal','stress','drift','bursts','permanent','random'],code=33,inputs=10,state=17),indent=2))

