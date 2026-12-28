"""Standalone checker for universal sensitivity. Uses no flow code.

For a lower bound assign prices to *all* edges, including those that cannot
occur in a simultaneous optimizer. Equality of the original objective removes
the penalty. Feasible tables with the stated values certify the reverse bound.
"""
import json,csv,sys,copy
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
with (ROOT/'evidence/panel.csv').open()as f:
    table={r['id']:r for r in csv.DictReader(f)}
x={i:min(int(r['day']or 1),862) for i,r in table.items()if r['arm']=='tr8'}
assert len(x)==78
fixed={('recorded',700):(8424,35276,-1580,1404),('recorded',816):(3834,13002,-442,864),
       ('both',700):(8424,24899,-2207,203),('both',816):(3834,10012,-340,356)}


def active(c,radius):
    # Use integer quarter nanounits and verify an explicit choice of five values.
    step=radius*4000000000
    assert step.denominator==1 and step>=0
    step=int(step)
    good=set()
    for i in x:
        vals=[table[i]['w'+str((585 if c==700 else 711)+21*k)]for k in range(5)]
        if not all(vals):continue
        assert table[i]['free']=='0'
        scaled=[Q(v)*4000000000 for v in vals]
        assert all(s.denominator==1 and int(s)%4==0 for s in scaled)
        a,b,f,d,e=map(int,scaled)
        high=min(a+step,d+step,e+step)
        if high>=a-step and (high>b-step or high>f-step):good.add(i)
    return good

base={c:active(c,0) for c in [700,816]}


def edge(c,i,t):return max(0,x[i]-max(c,t))


def check_prices(rec,tasks):
    case=rec['case']
    y=Counter()
    for z in table.values():
        if z['arm']=='adlib':
            t=862 if case=='both'and z['free']=='1'else min(862,int(z['day']or 862))
            y[t]+=13
    assert sum(y.values())==1404
    # Construct upper prices for twice the baseline signed sum from day cuts.
    a=Counter(dict.fromkeys(x,0))
    b=Counter(dict.fromkeys(y,0))
    for cut in base:
        for t in range(cut+1,863):
            M={i for i in x if i in base[cut] and x[i]>=t}
            N={i for i in x if i not in base[cut] and x[i]>=t}
            tail=sum(w for z,w in y.items() if z>=t)
            # Average the two upper (lower) bounds at a tie.
            A=int(18*len(M)<=1404-tail)+int(18*len(M)<1404-tail)
            B=int(18*len(N)>=tail)+int(18*len(N)>tail)
            for i in M:a[i]+=A
            for i in N:a[i]-=B
            for z in y:b[z]+=2-A if z<t else B
    score=sum(2*fixed[case,d][0]-fixed[case,d][1] for d in base)
    assert 18*sum(a.values())+sum(w*b[t]for t,w in y.items())==2*score
    gap={(i,t):a[i]+b[t]-2*sum((1 if i in base[d] else -1)*edge(d,i,t)for d in base)
         for i in x for t in y}
    assert min(gap.values())==0
    for side,chosen,expected in tasks:
        d=rec[side]
        def cost(i,t):
            return sum(edge(c,i,t)for c,m in chosen.items()if i in m)
        alpha=d['alpha']
        beta={int(t):v for t,v in d['beta'].items()}
        assert alpha.keys()==x.keys() and beta.keys()==y.keys()
        assert all(type(v)==int for v in [*alpha.values(),*beta.values(),d['U']])
        left,right=Counter(),Counter()
        for i,t,v in d['plan']:
            assert i in x and t in y and type(v)==int and v>0
            left[i]+=v
            right[t]+=v
        assert left==dict.fromkeys(x,18) and right==y
        for cut,marked in base.items():
            U=sum(v*edge(cut,i,t)for i,t,v in d['plan']if i in marked)
            gross=sum(v*edge(cut,i,t)for i,t,v in d['plan'])
            assert (U,gross)==fixed[case,cut][:2]
        U=sum(v*cost(i,t)for i,t,v in d['plan'])
        assert U==d['U']==expected
        assert U==18*sum(alpha.values())+sum(beta[t]*w for t,w in y.items())
        slack={(i,t):alpha[i]+beta[t]-cost(i,t)for i in x for t in y}
        penalty=max([0]+[(slack[k]+v-1)//v for k,v in gap.items()if v>0])
        assert all(slack[k]<=penalty*v for k,v in gap.items())
        yield side,penalty


def validate(rec):
    case,c=rec['case'],rec['cut']
    _,P,neg,pos=fixed[case,c]
    assert rec['P']==P
    radius=Q(rec['radius'])
    assert isinstance(rec['open'],bool)
    unit=Q(1,4000000000)
    assert (radius/unit)%2==0
    low=radius if rec['open']else radius-unit
    high=low+unit
    marks=[active(c,r)for r in [low,high]]
    assert sorted(marks[1]-marks[0])==rec['pivots'] and len(rec['pivots'])==1
    tasks=[(side,{c:chosen},Q(margin+P,2))
           for side,chosen,margin in zip(('before','after'),marks,(neg,pos))]
    yield from check_prices(rec,tasks)


def check_joint(data,records):
    assert len(records)==2 and {d['case']for d in records}=={'both','recorded'}
    for rec in records:
        case=rec['case']
        r,op=max((Q(z['radius']),z['open'])for z in data if z['case']==case)
        assert not op and r==Q(rec['radius'])
        a,b,s={'recorded':(18340,6987,26313),'both':(12555,5184,19950)}[case]
        assert a+b<s and all(2*u>fixed[case,c][1] for c,u in [(700,a),(816,b)])
        groups={c:active(c,r)for c in [700,816]}
        tasks=[('early',{700:groups[700]},a),('late',{816:groups[816]},b),('sum',groups,s)]
        prices=dict(check_prices(rec,tasks))
        print('PASS joint-radius full-graph bounds',case,prices,'minimum gap',s-a-b)


def check(data,out=None):
    assert len(data)==4 and {(r['case'],r['cut']) for r in data}==set(fixed)
    flat=[]
    for r in data:
        for side,price in validate(r):
            prefix=[r[k]for k in ('case','cut','radius','open')]+[side]
            d=r[side]
            flat.extend(prefix+['a',i,'',v] for i,v in d['alpha'].items())
            flat.extend(prefix+['b','',t,v] for t,v in d['beta'].items())
            flat.extend(prefix+['p',i,t,v]for i,t,v in d['plan'])
            if out:print('Verified on full graph',*prefix,'penalty',price,'U',d['U'])
    if out:
        with Path(out).open('w',newline='')as f:
            w=csv.writer(f)
            w.writerow(['policy','cut','radius','strict','side','kind','id','day','value'])
            w.writerows(flat)


if __name__=='__main__':
    data=json.loads((ROOT/'certificates/universal.json').read_bytes())
    check(data,sys.argv[1]if len(sys.argv)>1 else None)
    check_joint(data,json.loads((ROOT/'certificates/joint.json').read_bytes()))
    for kind in ('alpha','plan','open','radius'):
        rec=copy.deepcopy(data[0])
        if kind=='alpha':rec['after']['alpha']['m271']+=1
        elif kind=='plan':rec['before']['plan'][0][2]+=1
        elif kind=='open':rec['open']=not rec['open']
        else:rec['radius']='0.3244286845'
        try:list(validate(rec))
        except AssertionError:continue
        raise AssertionError('universal mutation accepted: '+kind)
    print('PASS fourteen optimal plans, full-graph prices and four expected rejections')

