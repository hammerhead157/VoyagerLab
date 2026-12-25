from prepare_run import *
from inspect36 import execute
from statistics import mean
def read(f):return json.loads(f.read_text())
def verify():
    original=read(A/'browser.json')
    three=read(P/'three.json')
    assert three['roms']==original['roms']+[machine(direct(18))]
    assert three['errors']==three['remote']==[]
    assert len(three['batch'])==len(original['batch'])==13247
    cpu=direct(18)
    for old,row in zip(original['batch'],three['batch']):
        assert row[:4]==old[:4]
        out=row[4]
        assert {k:out[k] for k in old[4]}==old[4]
        v=execute(cpu,row[3],out['mask'])
        assert out['direct']==dict(label=v['label'].title(),scores=v['scores'],tick=v['instructions'])
        for k in ('label','scores'):assert out['direct'][k]==out['tiny'][k]==out['base'][k]
    for s in ('fine','coarse','missing'):
        group=[r[4] for r in three['batch'] if (r[0] if r[4]['mask']==255 else 'missing')==s]
        print(s,len(group),{k:mean(r[k]['tick'] for r in group) for k in ('base','tiny','direct')})
    return three
if __name__=='__main__':verify()

