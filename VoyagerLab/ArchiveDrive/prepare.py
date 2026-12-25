"""Read the ten fixed SPDF annual files and retain all calendar windows."""
from pathlib import Path
import calendar,datetime as dt,hashlib,json,gzip
from decimal import Decimal
P=Path(__file__).resolve().parent
L=P.parent
years=(1978,1979,1980,1989,1999,2005,2011,2012,2013,2024)
def sha(b):return hashlib.sha256(b).hexdigest()
meta=json.loads((L/'sources/provenance.json').read_text())
def raw(name):
    b=gzip.decompress((L/'sources'/(name+'.gz')).read_bytes())
    m=meta[name]
    assert len(b)==m['source_bytes'] and sha(b)==m['source_sha256']
    assert m['url']=='https://spdf.gsfc.nasa.gov/pub/data/voyager/voyager1/merged/'+name
    return b
def encode(x,floor):
    valid=[v for v in x if v is not None]
    lo=min(valid,default=0)
    step=max(floor,(max(valid,default=0)-lo+254)//255)
    data=[(v-lo+step//2)//step if v is not None else 0 for v in x]
    assert all(0<=n<=255 for n in data)
    mask=sum(1<<i for i,v in enumerate(x) if v is not None)
    return dict(lo=lo,step=step,data=data,mask=mask)
def make():
    assert sha((L/'Drive3D/Voyager-Drive.html').read_bytes())=='0ded8e69d5e03d533a92da005a8c08c758a555aebfc6f14c5cac2bb1b3e6a7d3'
    assert b'Field Magnitude Average' in raw('vy1mgd.txt')
    windows=[]
    for year in years:
        lines=raw('vy1_%s.asc'%year).splitlines()
        assert len(lines)==24*(365+calendar.isleap(year))
        values=[]
        for i,line in enumerate(lines):
            fields=line.split()
            assert list(map(int,fields[:3]))==[year,1+i//24,i%24]
            v=Decimal(fields[6].decode())*1000
            assert 0<=v<=999999 and int(v)==v
            values.append(None if v==999999 else int(v))
        for h in range(0,len(lines),8):
            x=values[h:h+8]
            start=dt.datetime(year,1,1)+dt.timedelta(hours=h)
            windows.append(dict(start=start.isoformat(timespec='hours'),pT=x,fine=encode(x,1),coarse=encode(x,10)))
    return windows
if __name__=='__main__':
    ws=make()
    (P/'windows.json').write_text(json.dumps(ws,separators=(',',':')))
    print(len(ws),'blocks',sum(w['fine']['mask']==255 for w in ws),'complete')

