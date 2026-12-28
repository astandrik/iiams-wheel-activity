"""What if the *specific* primary witness in faces.json is fixed throughout?

Arc weights, control dates and treated dates are fixed. A complete treated
five is edited only within its own window. The row contributions are then
constants, so the first possible majority is a weighted order statistic.
No LP, curve fit or coverage assumption is added here.
"""
import csv,json,sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from decimal import Decimal

ROOT=Path(__file__).resolve().parents[1]


def gates(row,base):
    fields=[row['w'+str(base+21*i)] for i in range(5)]
    if not all(fields):return None
    a,b,c,d,e=map(F,fields)
    hi=min(a,d,e)
    # The largest available reference is hi + radius. Each of
    # (a - radius) and (min(b,c) - radius) must lie below it,
    # with equality allowed only in the former constraint.
    return (max(a,min(b,c))-hi)/2,min(b,c)>=a


def decimal(x):return str(Decimal(x.numerator)/Decimal(x.denominator))


def crossing(ids,base,units):
    entries=Counter()
    for i,r in ids.items():
        gate=gates(r,base)
        if gate is not None and units[i]:
            entries[gate]+=units[i]
    total=sum(units.values())
    below=0
    for (radius,right),gain in sorted(entries.items()):
        if 2*(below+gain)>=total:
            return radius,right,total,2*below-total,2*(below+gain)-total
        below+=gain
    raise AssertionError('No crossing')


def run():
    with (ROOT/'evidence/panel.csv').open()as f:panel=list(csv.DictReader(f))
    rows={r['id']:r for r in panel if r['arm']=='tr8'}
    cols={r['id']:r for r in panel if r['arm']=='adlib'}
    table=json.loads((ROOT/'results/faces.json').read_bytes())
    free=json.loads((ROOT/'independent/certificates-C.json').read_bytes())
    universal=json.loads((ROOT/'certificates/universal.json').read_bytes())
    result={}
    for variant in ('recorded','both'):
        one=[]
        plan=table[variant+'-soft-documented']['common']
        left,right=Counter(),Counter()
        for i,j,mass in plan:
            assert mass>0 and i in rows and j in cols
            left[i]+=mass
            right[j]+=mass
        assert left==dict.fromkeys(rows,18) and right==dict.fromkeys(cols,13)
        x={i:min(862,int(r['day']or 1))for i,r in rows.items()}
        y={j:(862 if variant=='both'and r['free']=='1'else min(862,int(r['day']or 862))) for j,r in cols.items()}
        for cut,base in ((700,585),(816,711)):
            units=Counter()
            for i,j,mass in plan:
                units[i]+=mass*max(0,x[i]-max(cut,y[j]))
            r,right,P,before,after=crossing(rows,base,units)
            old=sum(units[i]for i,s in rows.items()if gates(s,base)==(0,False))
            assert (old,P)==({('recorded',700):(8424,35276),('recorded',816):(3834,13002),
                              ('both',700):(8424,24899),('both',816):(3834,10012)})[variant,cut]
            expected={('recorded',700):('0.089310100',-536,124),
                      ('recorded',816):('0.044702957',-1064,510),
                      ('both',700):('0.064436906',-393,673),
                      ('both',816):('0.0419292735',-196,270)}[variant,cut]
            assert not right and (r,before,after)==(F(expected[0]),*expected[1:])
            one.append((r,right))
            print('PASS fixed table',variant,cut,decimal(r),'closed',P,before,after)
        whole=max((F(t['radius']),t['open'])for t in universal if t['case']==variant)
        stages=free['narrow' if variant=='recorded' else 'broad']
        cases=[(F(str(stages[k]['infimum'])),True)for k in ['free_joint_table','fixed_baseline_denominators']]
        cases.extend([max(one),whole])
        assert cases==sorted(cases) and [t for _,t in cases]==[True,True,False,False]
        result[variant]=[dict(radius=decimal(r),open=t)for r,t in cases]
    path=ROOT/'certificates/pairing-choice.json'
    if sys.argv[1:]==['--write']:
        path.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    else:assert json.loads(path.read_bytes())==result


if __name__=='__main__':
    run()
