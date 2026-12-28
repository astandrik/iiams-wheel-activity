"""Finite falsification checks for the mathematical claims, no study input.

solve(case) runs a self-contained group of exact tests. These are regression
checks for implementation and boundary conventions, not proofs by sampling.
"""
from itertools import combinations, permutations, product
from fractions import Fraction
import random


def scores(x, flags, matched, cuts, num=1, den=2):
    return tuple(sum((den*selected-num)*max(0, t-max(y,c))
                     for t,selected,y in zip(x,mark,matched))
                 for c,mark in zip(cuts,flags))


def many(k,strict):
    r=4 if strict else 1
    c=4*k*r
    x=[c+2*r+int(strict)]+[c+2*r]*k+[c+(2*k+3)*r]
    labels=[[1]+[0]*(k+1),[1]*(k+1)+[0]]
    y=[0]+[c]*k+[c+r]
    assert scores(x,labels,y,[0,c])==(int(strict),)*2
    for j in range(k+2):
        for v in range(c+r+1):
            new=y.copy()
            new[j]=v
            s,t=scores(x,labels,new,[0,c])
            loss=(3*int(strict)-s-2*t)
            assert loss>=0 and (loss==0)==(v==y[j])
            if 0<j<=k:
                assert loss==abs(c-v)
    return len(y)*(c+r+1)


def hard(weights,strict):
    m=len(weights)
    S=sum(weights)
    items=[2*m*a for a in weights]+[0]*m
    B=2*S+4
    h=S+1
    cut=B+2*max(items)
    d=cut-h
    Y=cut+max(items)+1
    X=Y+4*(Y-cut)-S
    scale=m+1 if strict else 1
    lows=[(cut-B-2*t)*scale for t in items]+[(d-1)*scale]*(4*m)
    highs=[(cut+t)*scale for t in items]+[d*scale]*(4*m)
    assert min(lows)>=0 and max(highs)<Y*scale<X*scale
    accepts=0
    # The dummy intervals are identical, so enumerate their count.
    for count in range(m+1):
        for chosen in combinations(range(2*m),m-count):
            act=set(chosen)|set(range(2*m,2*m+count))
            s=sum(items[j] for j in chosen)
            xx=[(X*scale+strict if i in act else Y*scale) for i in range(6*m)]
            rr=[[int(i in act) for i in range(6*m)]]*2
            yy=[(lows[i] if i in act else highs[i])for i in range(6*m)]
            early,late=scores(xx,rr,yy,[0,cut*scale])
            assert early==scale*(s-m*S-count)+strict*m
            assert late==scale*(m*S-s)+strict*m
            ok=min(early,late)>=int(strict)
            assert ok==(count==0 and s==m*S)
            accepts+=ok
    reference=any(2*sum(v*b for v,b in zip(weights,row))==S for row in product([0,1],repeat=m))
    assert bool(accepts)==reference
    return int(reference)


def order(seed):
    rng=random.Random(seed)
    n=rng.randint(2,5)
    w=[rng.randint(0,8) for _ in range(n)]
    labels=[rng.randrange(2) for _ in w]
    x=list(range(n))
    x.sort(key=lambda k:(1-labels[k],-w[k] if labels[k]else w[k]))
    spans=[sorted([rng.randrange(8),rng.randrange(8)])for _ in w]
    cuts=[0,2,4]
    num=rng.randrange(1,5)
    den=5
    def s(y):return scores([w[i]for i in x],[[labels[i]for i in x]]*len(cuts),y,cuts,num,den)
    frontier=set()
    for v in product(*spans):
        frontier.add(s(sorted(v)))
    for _ in range(10):
        y=[rng.randint(a,b)for a,b in spans]
        top=s(sorted(y))
        for z in permutations(y):
            assert all(u>=v for u,v in zip(top,s(z)))
        assert any(all(u>=v for u,v in zip(e,top))for e in frontier)
    return 1


def solve(case):
    mode,n=case
    if mode=='nested':
        return dict(points=sum(many(k,st) for k in range(1,n+1)for st in [False,True]))
    if mode=='binary':
        a=[hard(w,st) for w in combinations_with_repetition(n) for st in [False,True]]
        return dict(instances=len(a),yes=sum(a),no=len(a)-sum(a))
    if mode=='order':
        return dict(couplings=sum(order(k) for k in range(n)))
    raise ValueError(mode)


def combinations_with_repetition(n):
    from itertools import combinations_with_replacement
    for m in range(1,n+1):
        yield from combinations_with_replacement(range(1,5),m)


if __name__=='__main__':
    import json
    for c in [('nested',16),('binary',4),('order',240)]:
        print(c,json.dumps(solve(c),sort_keys=True))

