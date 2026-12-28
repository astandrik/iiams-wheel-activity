"""Vary the identities of extendible records while retaining documented labels.

The lower bounds use no solver. The two positive examples come with plans
and can be verified by summation alone.
"""
from collections import Counter
from pathlib import Path
import csv,json,sys
from fractions import Fraction as Q
from universal import minimum

ROOT=Path(__file__).resolve().parents[1]
with (ROOT/'evidence/panel.csv').open()as f:rows=list(csv.DictReader(f))
x0={r['id']:min(862,int(r['day']or 1))for r in rows if r['arm']=='tr8'}
y0={r['id']:min(862,int(r['day']or 862))for r in rows if r['arm']=='adlib'}
cuts=[700,816]


def returns(r,base):
    v=[r['w'+str(base+21*s)]for s in range(5)]
    if not all(v):return False
    a,b,f,d,e=map(Q,v)
    return min(b,f)<a<=min(d,e)


M=[{r['id'] for r in rows if r['id']in x0 and returns(r,base)}for base in (585,711)]
assert list(map(len,M))==[4,5] and not (M[0]&M[1])


def ceiling(x,h,k):
    U=18*sum(max(0,x[i]-cuts[h])for i in M[h])
    V=sum(max(0,18*sum(d>=t for i,d in x.items()if i not in M[h])-
              13*(sum(d>=t for d in y0.values())+k))for t in range(cuts[h]+1,863))
    return U,V


def obstruction():
    # Early-only rows cannot earn more in the sum beyond the later cut.
    # Later-only rows have already reached the later cut, and cannot benefit
    # from extension in the sum. All other rows have nonpositive signs.
    assert min(x0[i]for i in M[1])>=816
    best={i:max(d,816)if i in M[0]else d for i,d in x0.items()}
    assert [ceiling(best,h,9)for h in [0,1]]==[(9414,9933),(3834,3786)]
    assert 9414-9933+3834-3786==-471
    assert ceiling(x0,0,10)==(8424,8540)
    assert 8424+18*6<8540<8424+18*7


def example(k):
    x=x0.copy()
    if k==10:x['m415']+=7
    changes=sorted(y0,key=y0.get)[:k]
    y=y0|dict.fromkeys(changes,862)
    by=Counter()
    for t in y.values():by[t]+=13
    # A scalar objective only helps find a witness. The two positive
    # margins are verified directly, independently of this choice of weights.
    weights=(10,1) if k==10 else (1,1)
    offset=162*weights[0]+46
    edges=[(i,t,offset-sum(w*(1 if i in marked else -1)*max(0,d-max(t,c))
                   for w,marked,c in zip(weights,M,cuts))) for i,d in x.items()for t in by]
    data=minimum(x,by,edges)
    return dict(k=k,control=changes,treated={'m415':776} if k==10 else {},plan=data['plan'])


def verify(d):
    k=d['k']
    assert k in (10,11) and len(d['control'])==len(set(d['control']))==k
    assert all(j in y0 and not j.startswith('gap')and y0[j]<862 for j in d['control'])
    assert x0['m415']==769 and d['treated']==({'m415':776}if k==10 else {})
    x=x0|d['treated']
    y=y0|dict.fromkeys(d['control'],862)
    expected=Counter()
    for t in y.values():expected[t]+=13
    left,right=Counter(),Counter()
    for i,t,w in d['plan']:
        assert type(w)==int and w>0
        left[i]+=w
        right[t]+=w
    assert left==dict.fromkeys(x,18) and right==expected
    values=[]
    for c,mark in zip(cuts,M):
        u=v=0
        for i,t,w in d['plan']:
            if i in mark:u+=w*max(0,x[i]-max(t,c))
            else:v+=w*max(0,x[i]-max(t,c))
        assert u>v
        values.extend((u,v))
    assert values=={10:[8550,8540,3756,3266],11:[8424,7456,3776,2827]}[k]
    print('PASS unknown extension identities',k,d['treated'],values)


if __name__=='__main__':
    obstruction()
    p=ROOT/'certificates/identities.json'
    if sys.argv[1:]==['--write']:
        examples=[example(k)for k in (10,11)]
        for rec in examples:verify(rec)
        p.write_text(json.dumps(examples,separators=(',',':'))+'\n')
    else:
        examples=json.loads(p.read_bytes())
        assert [r['k']for r in examples]==[10,11]
        for rec in examples:verify(rec)

        if len(sys.argv)==2:
            with Path(sys.argv[1]).open('w',newline='')as f:
                csvout=csv.writer(f)
                csvout.writerow(['k','id','day','units'])
                for rec in examples:
                    for edge in rec['plan']:csvout.writerow([rec['k'],*edge])

