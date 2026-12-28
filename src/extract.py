"""Rebuild the analysis panel and independently read the male survival curves.

Restricted to Figshare 31894711 v1 and the publisher PDF pinned in provenance.
No R code from the source archive is executed. Python >=3.11 and pypdf.
"""
from pathlib import Path
import argparse, csv, json, hashlib, re
from collections import Counter
from datetime import date
from decimal import Decimal
from fractions import Fraction as Q

ROOT=Path(__file__).resolve().parents[1]
INPUTS=json.loads((ROOT/'evidence/inputs.json').read_text())
NATURE='d2ec18af7b3201b0aefe7daf97563d600e38432ef92d6a43f38b09ebb3e821e1'
# Nominal males and main-curve counts from paper (study design and survival methods).
ARMS={'tr8': (78,73), 'adlib':(108,99)}
STARTS=[585,606,627,648,669,711,732,753,774,795]
DOB=date(2021,3,30)

def write(out, rows):
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def publisher(path):
    from pypdf import PdfReader
    assert hashlib.sha256(path.read_bytes()).hexdigest()==NATURE
    reader=PdfReader(path)
    curves=[]
    for obj,orders in [(8139,['F_AL','F12','F8','adlib','M12','tr8']),
                       (4975,['adlib','M12','tr8','pilot12','pilotAL'])]:
        stream=reader.get_object(obj).get_data()
        paths=list(re.finditer(rb'(?m)^0 0 m\n((?:[.0-9-]+ [.0-9-]+ l\n){60,})S',stream))
        assert len(paths)==len(orders),(obj,len(paths))
        for name,m in zip(orders,paths):
            if name not in ARMS:continue
            points=[tuple(Q(v.decode())for v in line.split()[:2])for line in m[1].splitlines()]
            assert len(points)%2==0
            x0=y0=0
            for j,((u,v),(x,y))in enumerate(zip(points[::2],points[1::2]),1):
                assert x==u and v==y0 and y<y0 and x>x0
                x0,y0=x,y
                # Coordinates in billionths of a native drawing unit.
                assert (10**9*x).denominator==(10**9*y).denominator==1
                curves.append(dict(object=obj,arm=name,step=j,
                                   x=int(x*10**9),drop=int(-y*10**9)))
    return curves

def infer(curve, registry, n, eps):
    """Exact affine feasibility, conditional on a unit empirical staircase."""
    days=sorted(registry)
    N=len(days)
    xx=[int(z['x'])for z in curve]
    levels=[Q(int(z['drop'])*n,int(curve[-1]['drop']))for z in curve]
    ranks=[0]+[round(z) for z in levels]
    assert max(abs(z-r) for z,r in zip(levels,ranks[1:]))<=Q(1,20)
    mult=[b-a for a,b in zip(ranks,ranks[1:])]
    assert min(mult)>0 and sum(mult)==n and 0<eps<Q(1,4)
    possibilities=[]
    # At most N-n entries can be skipped, including at either tail.
    for low in sorted(set(days[:N-n+1])):
        for high in sorted(set(days[n-1:])):
            estimated=[low+Q((x-xx[0])*(high-low),xx[-1]-xx[0])for x in xx]
            t=list(map(round,estimated))
            if any(abs(x-y)>2*eps for x,y in zip(estimated,t)):continue
            if any(x>=y for x,y in zip(t,t[1:])):continue
            counts=Counter(dict(zip(t,mult)))
            if counts-Counter(days):continue
            # Eliminate the intercept. Every slope must meet all pairwise bounds.
            diffs=[(t[j]-t[i],xx[j]-xx[i])for j in range(len(t))for i in range(j)]
            lb=max((dt-2*eps)/dx for dt,dx in diffs)
            ub=min((dt+2*eps)/dx for dt,dx in diffs)
            if not (0<lb<=ub):continue
            intercept=max(d-eps-lb*x for d,x in zip(t,xx))
            assert all(abs(d-lb*x-intercept)<=eps for d,x in zip(t,xx))
            omitted=sorted((Counter(days)-counts).elements())
            assert all(days.count(day)==omitted.count(day)for day in set(omitted))
            possibilities.append((omitted,str(lb),str(intercept)))
    assert len(possibilities)==1
    return possibilities[0]

def derive(reg, health, curves, out):
    out.mkdir(parents=True,exist_ok=True)
    assert len(reg)==len({x['MouseID']for x in reg})==516
    byid={}
    for pos,r in enumerate(reg,2):
        if r['Sex']!='M' or r['Feeding'] not in ARMS:continue
        i=int(r['MouseID'])
        D=int(r['LifespanDays'])
        assert date.fromisoformat(r['DOB'])==DOB and (date.fromisoformat(r['DOD'])-DOB).days==D
        byid[i]=dict(id='m'+str(i),arm=r['Feeding'],row=pos,day=D)
    cal=[]
    for arm,(size,n) in ARMS.items():
        subset=[r for r in byid.values() if r['arm']==arm]
        chosen=[]
        for obj in (8139,4975):
            series=[r for r in curves if r['arm']==arm and int(r['object'])==obj]
            for eps in (Q(1,5),Q(249,1000)):
                excluded,slope,intercept=infer(series,[z['day']for z in subset],n,eps)
                names=sorted([r['id'] for r in subset if r['day'] in excluded])
                chosen.append(names)
                cal.append(dict(arm=arm,object=obj,steps=len(series),n=n,eps=str(eps),
                                slope=slope,offset=intercept,omitted=' '.join(names)))
        assert len(set(map(tuple,chosen)))==1
        for r in subset:r['free']=int(r['id'] in chosen[0])
    positions={}
    for p,r in enumerate(health,2):
        i=int(r['MouseID'])
        if i not in byid:continue
        start=int(r['age_days'])
        if start not in STARTS:continue
        a=byid[i]
        assert (date.fromisoformat(r['date'])-DOB).days==start
        assert int(r['lifespan'])==a['day'] and r['sex']=='M' and r['feeding']==a['arm']
        assert (i,start) not in positions
        val=r['wheel_average']
        if val in ('NA','NaN',''):val=''
        else:assert Decimal(val).is_finite()
        positions[i,start]=(p,val)
    outrows=[]; partial=[]; ledger=[]
    for arm,(size,n) in ARMS.items():
        armkeys=sorted(i for i,r in byid.items() if r['arm']==arm)
        for i in armkeys:
            z=byid[i].copy()
            for start in STARTS:
                p,val=positions.get((i,start),('',''))
                state=('absent' if not p else 'blank' if not val else
                       'partial' if z['day']<start+21 else 'observed')
                ledger.append(dict(id=z['id'],start=start,line=p,status=state))
                if z['day']<start+21:
                    if val:partial.append(dict(id=z['id'],start=start,D=z['day'],line=p))
                    val=''
                z['w'+str(start)]=val
            outrows.append(z)
        for j in range(size-len(armkeys)):
            name=f'gap_{arm}_{1+j}'
            outrows.append(dict(id=name,arm=arm,row='',day='',free=1))
            ledger.extend(dict(id=name,start=start,line='',status='unlinked')for start in STARTS)
    assert len(outrows)==186 and len(partial)==22
    for arm,j,full,all_readings in [('tr8',0,67,67),('tr8',1,53,54),('adlib',0,85,86),('adlib',1,50,50)]:
        values=STARTS[5*j:5*j+5]
        outcomes=[]
        for span in (21,14):
            complete=set()
            mild=set()
            strict=set()
            for i,z in byid.items():
                if z['arm']!=arm:continue
                cells=[positions.get((i,t),(None,''))[1] if t+span<=z['day'] else ''for t in values]
                if not all(cells):continue
                complete.add(i)
                a,b,m,d,e=map(Decimal,cells)
                if min(b,m)<a<=min(d,e):mild.add(i)
                if max(b,m)<a<=min(d,e):strict.add(i)
            assert len(complete)==(full if span==21 else all_readings)
            outcomes.append((mild,strict))
        assert outcomes[0]==outcomes[1]
    print('PASS 14-day span sensitivity, same documented IDs under both rules')
    write(out/'curve-check.csv',cal)
    write(out/'panel.csv',outrows)
    write(out/'partial.csv',partial)
    write(out/'link-ledger.csv',ledger)
    print('grid cells',dict(Counter(r['status']for r in ledger)))
    print('PASS',len(byid),'named records,',len(positions),'linked positions,',len(partial),'partial values masked')
    print([r['omitted'] for r in cal[::4]])

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('raw',type=Path)
    ap.add_argument('output',type=Path)
    args=ap.parse_args()
    for name,(_,size,sha) in INPUTS.items():
        p=args.raw/name
        assert p.stat().st_size==size and hashlib.sha256(p.read_bytes()).hexdigest()==sha,name
    lines=(args.raw/'Iiams_2026_public_code.Rmd').read_text().splitlines()
    assert 'add_data_to_master' in lines[1523]
    assert 'healthspan_index.csv' in lines[1680] and 'wheel_average' not in lines[1679]
    with (args.raw/'healthspan_index.csv').open() as f:
        hdr=next(csv.reader(f))
        assert len(hdr)==21 and 'wheel_average' in hdr and 'date' in hdr
    curves=publisher(args.raw/'nature.pdf')
    args.output.mkdir(exist_ok=True,parents=True)
    write(args.output/'vertices.csv',curves)
    derive(rows(args.raw/'mouse_data.csv'),rows(args.raw/'healthspan_index.csv'),curves,args.output)
if __name__=='__main__':main()
