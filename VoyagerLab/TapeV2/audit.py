import csv,json,collections
from pathlib import Path
w=json.loads(Path('../ArchiveDrive/windows.json').read_text())
ref={(m,r['start']):r[m] for r in w for m in ['fine','coarse'] if m=='fine' or r[m]['mask']==255}
seen=set()
for r in csv.DictReader(open('bits.csv')):
 k=r['mode'],r['start']
 f=int(r['fault'])
 assert (k,f) not in seen
 seen.add((k,f))
 a=ref[k]
 assert int(r['mask'])==a['mask']
 x=int.from_bytes(bytes(a['data']),'big')
 y=int(r['hex'],16)
 lost=int(r['lost'],16)>>16
 assert lost.bit_count()==int(r['erasures'])
 assert ((x^y)&~lost).bit_count()==int(r['errors'])
 if f==0:assert x==y and not lost and r['ok']=='1'
 if f==9:assert x^y==1<<39 and not lost
 if f==10:assert x^y==63<<36 and not lost
 if f==4:assert lost==255<<32 and not ((x^y)&~lost)
 if f==11:
  s=f'{x:064b}'
  cells=''.join('10' if b=='1' else '01' for b in s)
  pairs=[cells[2*i+(24<=i<48):2*i+2+(24<=i<48)] for i in range(64)]
  assert y==int(''.join('1' if v=='10' else '0' for v in pairs),2)
  assert lost==int(''.join('1' if v in ('00','11') else '0' for v in pairs),2)
assert len(seen)==66235
print('Verified',len(seen),'rows')
