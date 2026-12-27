from pathlib import Path
import csv,json,sys
sys.path.insert(0,'../ScaleDrive')
from shape import reference
def load(n):return json.loads(Path(n).read_text())
r=load('raw.json')
src=load('../sources/provenance.json')
assert len(r['files'])==10
for name,x in r['files'].items():
 assert x['adaptive']==x['fastAdaptive']==x['original']==src[name]['source_sha256']
assert sum(r['passes'].values())==3200028
print(r['passes'],sum(int(k)*v for k,v in r['passes'].items()))
p=load('predictions.json')
n=0
for row in csv.DictReader(open('predictions.csv')):
 h=list(map(int,row['history'].split()))
 assert reference(h)==row['shape']
 assert int(row['meanAlert'])==int(sum(h)>=64)
 assert int(row['alert'])==int(reference(h) in ('Ramp','Step','Spike'))
 n+=1
assert n==39693
print(n,'forecast labels matched. Both recovery policies reproduced all ten files.')
for name in ['shape','mean','last']:
 a=p['varying'][name]
 print(name,a['tp']/(a['tp']+a['fn']),a['tp']/(a['tp']+a['fp']))
