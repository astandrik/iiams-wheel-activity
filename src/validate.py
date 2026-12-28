"""A second reader of the witnesses. No numerical optimizer is required."""
from pathlib import Path
from collections import Counter, defaultdict
from fractions import Fraction as F
from decimal import Decimal
import os,csv,json,sys,copy,hashlib

ROOT=Path(__file__).resolve().parents[1]
C=(700,816)
FIELDS=[[f'w{585+21*j}'for j in range(5)],[f'w{711+21*j}'for j in range(5)]]
def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def indicators(vals,strict=False):
    a,b,c,d,e=map(Decimal,vals)
    return (b<a and c<a if strict else b<a or c<a)and d>=a and e>=a
def label(r,h,strict=False):
    vals=[r[v]for v in FIELDS[h]]
    return bool(all(vals))and indicators(vals,strict)

def check_matrix(edges,x,y):
    l=Counter();r=Counter()
    for i,j,u in edges:
        assert i in x and j in y and type(u)is int and u>0
        l[i]+=u;r[j]+=u
    assert len(x)==78 and len(y)==108
    assert l==dict.fromkeys(x,18) and r==dict.fromkeys(y,13)


def actual(edges,x,y,mm):
    check_matrix(edges,x,y)
    result=[]
    for h,c in enumerate(C):
        u=p=loss=0
        for i,j,w in edges:
            d=max(0,x[i]-c)-max(0,y[j]-c)
            if d>0:p+=w*d;u+=w*d*(i in mm[h])
            else:loss-=w*d
        z=18*sum(max(0,v-c) for v in x.values())-13*sum(max(0,v-c)for v in y.values())
        assert p-loss==z and z>0
        result.append([u,p-u])
    return result


def ordered(x,y,mark,h):
    # Expand marginals to units, entirely independent of layer/equality logic.
    ls=sorted(x,key=lambda i:(i not in mark,x[i] if i not in mark else -x[i]))
    rs=sorted(y.values())
    by=[0,0]
    for k in range(1404):
        i=ls[k//18]
        by[int(i not in mark)]+=max(0,x[i]-max(C[h],rs[k//13]))
    return by


def audit(root):
    def get(n):return rows(root/(n+'.csv'))
    def load(n):return json.loads((root/(n+'.json')).read_bytes())
    panel=rows(ROOT/'evidence/panel.csv')
    L={r['id']:r for r in panel if r['arm']=='tr8'}
    R={r['id']:r for r in panel if r['arm']=='adlib'}
    extra={i for i in L if L[i]['free']=='1'}
    assert len(extra)==5 and all(not L[i][v]for v in FIELDS[0]+FIELDS[1]for i in extra)
    actualT={i:min(int(row['day']or 1),862) for i,row in L.items()}
    actualY={i:min(int(row['day']or 862),862) for i,row in R.items()}
    broadY={i:862 if r['free']=='1' else actualY[i]for i,r in R.items()}
    def flags(strict):
        return [{i for i in L if label(L[i],h,strict)}for h in range(2)]
    allcases=get('cases');nplans=0
    assert len(allcases)==16
    for key,proof in load('faces').items():
        policy,rule,how=key.split('-')
        x=dict(actualT)
        y=actualY if policy=='recorded' else broadY
        mm=flags(rule=='strict')
        if how=='possible':
            for i in extra:
                if policy!='recorded' or not L[i]['day']:x[i]=862
                for h in range(2):
                    if x[i]>C[h]:mm[h].add(i)
        edges=proof['common']
        assert not proof['obstruction']
        uv=actual(edges,x,y,mm);nplans+=1
        for h in range(2):
            r,=[z for z in allcases if z['case']==key and int(z['start'])==C[h]]
            u,v=uv[h]
            assert uv[h]==[int(r['U']),int(r['V'])]==ordered(x,y,mm[h],h)
            assert F(u,u+v)==F(r['sharp'])
            assert int(r['loss'])==u+v-int(r['Zat'])
    assert nplans==8
    print('PASS 8 common assignments for 16 attained upper bounds')

    allsets=load('common')
    thresholds=get('thresholds')
    calls=0
    for r in thresholds:
        policy=r['policy'];shift=int(r['shift']); strict=int(r['strict']);budget=int(r['budget'])
        if not r['common']:
            assert budget<=2 and not r['first700'] and not r['first816']
            continue
        assert budget>=3
        delta=int(r['common'])
        assert max(int(r['first700']),int(r['first816']))==delta
        w=allsets['-'.join(r[x]for x in ('policy','shift','budget','strict'))]
        x=w['x'];y=w['y'];mm=list(map(set,w['marks']))
        assert set(x)==set(L) and set(y)==set(R)
        for i,t in (x|y).items():
            v=(L if i in L else R)[i]
            assert type(t)is int and 1<=t<=862
            if not v['day']:
                if policy=='named' and i in L:assert t<=700
            elif v['free']=='0':
                assert t==min(int(v['day']),862)
            else:
                assert t>=int(v['day'])+shift
                if i in L or policy=='both':assert t<=int(v['day'])+delta
        # Both periods have disjoint five-score blocks. Missing values on all
        # free treated rows allow either classification after a complete block.
        for h in range(2):
            assert mm[h]-extra==flags(False)[h]
            assert all(x[i]>=690+126*h for i in mm[h])
            for i in extra:
                if x[i]>=690+126*h:
                    filled=(1,0,0,1,1) if i in mm[h] else (1,1,1,1,1)
                    assert indicators(filled)==(i in mm[h])
        paid={i for i,j,b in w['edges'] if i in extra and b>0 and
            any(i in mm[h]and x[i]>max(C[h],y[j]) for h in range(2))}
        assert len(paid)==int(r['id_count'])<=budget
        gains=actual(w['edges'],x,y,mm)
        for h,(u,v)in enumerate(gains):
            assert (u,v)==(int(r['U'+str(h+1)]),int(r['V'+str(h+1)]))
            assert u-v>=strict
            if int(r['maxima_together']):assert [u,v]==ordered(x,y,mm[h],h)
        calls+=1
    assert calls==len(allsets)==36
    print('PASS 36 shared calendar and assignment certificates including paid-ID unions')
    cases=get('error-count')
    proofs=load('error-proofs')
    for key,w in proofs.items():
        used=set(w['changed']);n=len(used)
        policy=key[:-1]; x=dict(actualT); y=actualY if policy=='recorded'else broadY
        mm=[f|used for f in flags(False)]
        assert all(x[i]==862 and i not in f and all(L[i][v] for v in FIELDS[h])
                   for i in used for h,f in enumerate(flags(False)))
        ordered_uv=[ordered(x,y,mm[h],h)for h in range(2)]
        for h,(u,v)in enumerate(ordered_uv):
            rr,=[r for r in cases if r['clock']==policy and int(r['start'])==C[h]and int(r['budget'])==n]
            assert (u,v)==(int(rr['U']),int(rr['V']))
        if w['assignment']:
            assert actual(w['assignment'],x,y,mm)==ordered_uv
        else:
            # Check Hall obstruction directly via forbidden rectangles, without interval compression.
            z=w['hall']; sub=set(z['rows']); neighborhood=set()
            allowed={(i,j)for i in sub for j in y}
            for h in range(2):
                for t in range(C[h]+1,863):
                    M={i for i in x if x[i]>=t and i in mm[h]}
                    N={i for i in x if x[i]>=t and i not in mm[h]}
                    Y={j for j in y if y[j]>=t}
                    a=18*len(M)+13*len(Y)-1404
                    b=18*len(N)-13*len(Y)
                    def forbidden(i,j):
                        if i in M and j in Y and a<=0:return True
                        if i not in M and j not in Y and a>=0:return True
                        if i in N and j not in Y and b<=0:return True
                        if i not in N and j in Y and b>=0:return True
                        return False
                    allowed={(i,j)for i,j in allowed if not forbidden(i,j)}
            neighborhood={j for _,j in allowed}
            assert len(neighborhood)*13<len(sub)*18
            assert len(neighborhood)*13==z['capacity'] and len(sub)*18==z['need']
    print('PASS 14 reclassification cases with direct obstruction tests')
    def check_pert(w,policy):
        e=F(w['eps']);lower=F(w['r'])
        assert (w['side']=='above'and e>lower) or (w['side']=='at'and e==lower)
        x=actualT;y=actualY if policy=='recorded' else broadY
        prev=[];ms=[]
        for h in range(2):
            vv=w['values'][h];m=set(vv);ms.append(m)
            assert m==set(w['marks'][h])
            allowed=set()
            for i,row in L.items():
                if not all(row[j]for j in FIELDS[h]):continue
                v=[F(row[j])for j in FIELDS[h]]
                if i in m:
                    assert indicators(vv[i])
                    assert all(abs(z-F(q))<=e for z,q in zip(v,vv[i],strict=True))
                a,b,c,d,f=v
                if max(a-min(d,f),0)<=2*lower and min(b,c)-min(a,d,f)<2*lower:allowed.add(i)
            u,v=ordered(x,y,allowed,h)
            prev.append(u-v)
        assert min(prev)<0
        joint=actual(w['edges'],x,y,ms)
        assert joint==w['gains'] and min(u-v for u,v in joint)>0
    perturb=load('perturb')
    assert set(perturb)=={'recorded','both'}
    for key,w in perturb.items():check_pert(w,key)
    print('PASS two open perturbation boundaries and exact constructive shifts')
    # Ensure the independent checker can detect representative corruptions.
    w=perturb['recorded']
    for test in ('weight','score','equality','day','role'):
        bad=copy.deepcopy(w)
        if test=='weight':bad['edges'][0][2]+=1
        if test=='score':bad['values'][0]['m335'][0]='100'
        if test=='equality':bad['eps']=bad['r']
        if test=='day':bad['gains'][1][0]+=1
        if test=='role':bad['marks'][0].append('m317')
        try:check_pert(bad,'recorded')
        except AssertionError:print('EXPECTED REJECTION',test)
        else:raise AssertionError(test)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions must be enabled')
    audit(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'results')
