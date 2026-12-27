from pathlib import Path
import gzip,hashlib,json
import sys,struct,csv,json,hashlib
sys.path.insert(0,'../SimDirect-20261225')
from inspect36 import execute
b=open('watch43.rom','rb').read()
n=0
for row in csv.DictReader(open('../TapeV5/forecast.csv')):
 h=list(map(int,row['history'].split()))
 # Pass previous rejection separately in data word 9 using VM trailing data slot.
 z=execute((18,struct.unpack('<28H',b),[int(row['prev'])],-1),h)
 assert (z['label']=='ramp')==bool(int(row['watch']))
 n+=1
assert n==13680
print(n,'independent VM decisions verified')

raw=json.loads(Path('raw.json').read_text())
assert len(raw['files'])==10
total=0
for file,entry in raw['files'].items():
 data=gzip.decompress(Path('../sources/'+file+'.gz').read_bytes())
 assert hashlib.sha256(data).hexdigest()==entry['source']==entry['recovered']
 total+=len(data)
assert total==25600224
s=raw['stats']
assert s['v5']['errors']==s['v5']['rejected']==total//8
for k in ['v6','clean']:
 assert s[k]['exact']==total//8 and not any(s[k][i] for i in ['silent','errors','erasures','rejected'])
print(total,'archive bytes and recorded hashes verified')

