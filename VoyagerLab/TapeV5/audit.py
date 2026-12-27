import sys,struct,csv,json,hashlib
sys.path.insert(0,'../SimDirect-20261225')
from inspect36 import execute
b=open('watch60.rom','rb').read()
assert hashlib.sha256(b).hexdigest()==json.load(open('lock.json'))['sha']
n=0
for row in csv.DictReader(open('forecast.csv')):
 h=list(map(int,row['history'].split()))
 # Pass previous rejection separately in data word 9 using VM trailing data slot.
 z=execute((18,struct.unpack('<33H',b),[int(row['prev'])],-1),h)
 assert (z['label']=='ramp')==bool(int(row['watch']))
 n+=1
assert n==13680
print(n,'independent VM decisions verified')
