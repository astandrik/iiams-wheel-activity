"""Independent tests for the two-start size threshold, plus an easy-class check.

All row/column placements use exact integer masses after clearing denominators.
A column is a list of row indices per unit. Tests do not assume a bijection.
"""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations_with_replacement
from math import ceil
import random


def retest_order():
    comparisons=0
    for x,z in combinations_with_replacement(range(11),2):
        for y,w in combinations_with_replacement(range(11),2):
            for a,c in combinations_with_replacement(range(11),2):
                def val(x,y,t):return max(0,x-max(y,t))
                assert val(x,y,c)*val(z,w,a)<=val(x,y,a)*val(z,w,c)
                comparisons+=1
    # Reversing the order of x destroys the implication even for two rows.
    assert 3*(6+3)>6*(3+0) # x=(6,3), both controls 0, starts 0 and 3.
    return comparisons


def transform(x,types,ys,cols,lo,hi,first,last,num,den,strict):
    m=len(x);n=len(ys); cap=len(cols[0]);row=cap*n//m
    pos=den-num
    assert cap*num<=den*row and first<last and max(x)>max(hi,last)
    assert all(u in ('00','01','11') for u in types)
    assert cap*num%den==0
    quota=cap*num//den
    def check():
        assert all(lo<=y<=hi for y in ys) and all(len(c)==cap for c in cols)
        assert Counter(i for col in cols for i in col)==dict.fromkeys(range(m),row)
        return tuple(sum((pos if types[i][h]=='1' else -num)*max(0,x[i]-max(c,y))
                         for y,col in zip(ys,cols)for i in col)
                         for h,c in enumerate((first,last)))
    def passes(v):return min(v)>0 if strict else min(v)>=0
    def sort_columns(J):
        allrows=sorted((i for j in J for i in cols[j]),
            key=lambda i:(types[i]!='11', -x[i] if types[i]=='11'else x[i]))
        for b,j in enumerate(sorted(J,key=ys.__getitem__)):
            cols[j]=allrows[cap*b:cap*(b+1)]
    start=check()
    if not passes(start):return 'not feasible'
    j=min(range(n),key=ys.__getitem__)
    if ys[j]<=first: branch='below first'
    elif hi<=last or ys[j]>=last:
        sort_columns(range(n))
        branch='uniform region'
    else:
        low=[v for v,y in enumerate(ys)if y<last]
        old=ys.copy()
        for r in low:ys[r]=last
        if passes(check()):
            sort_columns(range(n))
            j=min(range(n),key=ys.__getitem__)
            branch='raise then sort'
        else:
            ys[:]=old
            sort_columns(low)
            t=ys[j]
            good=[i for i in cols[j]if types[i]=='11'and x[i]>t]
            assert good and passes(check())
            need=quota-len(good)
            branch='low block'
            if need>0:
                branch='exchange'
                src=good[0]
                shorts=[p for p,i in enumerate(cols[j]) if (types[i]!='11' and x[i]<last)
                        or (types[i]=='11' and x[i]<=t)]
                donors=[(v,p)for v in range(n)if v not in low for p,i in enumerate(cols[v])if i==src]
                assert min(len(shorts),len(donors))>=need
                for p,(r,s) in zip(shorts[:need],donors[:need]):
                    cols[j][p],cols[r][s]=cols[r][s],cols[j][p]
                assert passes(check())
    ys[j]=lo
    assert passes(check()),(branch,x,types,old if 'old' in locals()else (),ys,start)
    return branch


def draw_test(count):
    histogram=Counter()
    for seed in range(count):
        rng=random.Random(7351+seed)
        num,den=rng.choice([(1,2),(1,3),(2,5),(3,4),(2,3)])
        n=rng.randrange(2,6)
        m=rng.randrange(2,n*den//num+1)
        lo=rng.randrange(0,5);hi=rng.randrange(max(lo+2,6),11)
        first=rng.randrange(0,3);last=rng.randrange(3,10)
        x=[rng.randint(1,13)for i in range(m)]
        x[0]=max(last,hi)+1
        t=[rng.choice(('11','01','00'))for _ in range(m)]
        y=[rng.randrange(lo+1,hi)for j in range(n)]
        c=[i for i in range(m) for _ in range(n*den)]
        rng.shuffle(c)
        cols=[c[u:u+m*den]for u in range(0,len(c),m*den)]
        histogram[transform(x,t,y,cols,lo,hi,first,last,num,den,bool(seed%2))]+=1
    for strict in (False,True):
        result=transform([17,12,20,2],['11','01','00','00'],[2,12],
                         [[0,0,0,1,3,3,3,3],[0,1,1,1,2,2,2,2]],0,14,0,8,1,2,strict)
        assert result=='exchange'
    return dict(histogram)


def construct(m,n,q):
    """Use the published four-role construction at the requested size.
    Verify the certificate by a maximum-weight relaxation for fixed endpoint count.
    """
    p=1-q;h=Q(m,n);e=int(h)-1;A=m-e-2
    beta=1-q*(h-e);gamma=p*h-1
    assert e>=1 and A>0 and 0<beta<=p and gamma>0 and q*h>1
    lam=(q*h+1)/gamma
    a=int((1+lam)/(q*h-1))+1;w=int(1+lam)+1
    T=1
    while True:
        C=ceil(A*T/beta); c=a+C; d=ceil(p*(A+1)*T/q)-1
        if min(T,d)>w and A*T>1+q*h*n*w and q*C>lam*p*w:break
        T*=2
    b=c+w
    # Coordinates and row counts in type order: switching, permanent,
    # long negative and short negative. The proposed witness splits only
    # aggregate type masses across the one low column and the remaining columns.
    X=(c+T,c+T,c+d,a);counts=(A,1,1,e);low=(h-e-1,1,0,e)
    def value(j,z,cut):
        mark=j==1 or (j==0 and cut==c)
        return (int(mark)-q)*max(0,X[j]-max(cut,z))
    assert all(0<=v<=count for v,count in zip(low,counts)) and sum(low)==h
    def scores(cut):
        return sum(v*value(j,a,cut)+(counts[j]-v)*value(j,c,cut)for j,v in enumerate(low))
    first,second=scores(0),scores(c)
    assert 0<first<1 and 0<second<=q
    assert first+lam*second<min((q*h-1)*a,w)
    return (X,counts,low,value,first,second,lam,c,b,h,a)


def endpoint_dual(m,n,q):
    """For small samples, disprove feasibility on every boundary face directly.

    The first score forces a low column contributing positively relative
    to c. Preserve it at zero if it is an endpoint. Otherwise place it at
    a, its best date. With that low condition kept, a maximum of the
    weighted score over a boundary face occurs on knots. The dynamic
    program includes fractional tables via the integral transportation
    vertices after multiplying the row and column masses by n.
    """
    X,N,lo,price,f1,f2,lam,c,b,h,a=construct(m,n,q)
    assert N[0]*(X[0]-c)>1+q*h*n*(b-c)
    # The objective is affine in each date between successive knots.
    # For a given multiset of dates optimize over the four types.
    values=(0,a,c,b)
    def test(prices):
        from functools import lru_cache
        @lru_cache(None)
        def opt(cols,B,D,E):
            if not cols:
                assert B==D==E==0
                return 0
            k=cols[0]
            total=m*len(cols)
            A=total-B-D-E
            best=None
            for bb in range(max(0,m-A-D-E),min(B,m)+1):
                for dd in range(max(0,m-bb-A-E),min(D,m-bb)+1):
                    for ee in range(max(0,m-bb-dd-A),min(E,m-bb-dd)+1):
                        aa=m-bb-dd-ee
                        sc=sum(r*z for r,z in zip(prices[k],(aa,bb,dd,ee)))
                        cost=sc+opt(cols[1:],B-bb,D-dd,E-ee)
                        if best is None or cost>best:best=cost
            assert best!=None
            return best
        return lambda cols: opt(cols,N[1]*n,N[2]*n,N[3]*n)
    comb=[[price(j,z,0)+lam*price(j,z,c)for j in range(4)]for z in values]
    from math import lcm
    den=lcm(*(w.denominator for col in comb for w in col))
    upper=test(tuple(tuple(int(v*den) for v in row)for row in comb))
    costs={v:upper(v) for v in combinations_with_replacement(range(4),n)
           if v[0]==0 or v[-1]==3}
    # The weighted inequality alone is NOT a certificate without the low
    # condition. This is a negative control for dropping that hypothesis.
    if m==5 and n==2 and q==Q(1,2):
        assert (c,b,den,lam)==(169,180,2,9)
        assert costs[(2,3)]==24
    bound=max(v for k,v in costs.items() if k[0]<=1)
    assert bound<0,(m,n,q,bound)
    return Q(bound,den*n)


if __name__=='__main__':
    print('PASS ordered edge pairs',retest_order())
    print('PASS tested transformations',draw_test(3200))
    runs=0
    for n in range(2,14):
        for q in [Q(1,2),Q(1,3),Q(2,5),Q(3,10),Q(3,7),Q(1,10)]:
            for u in [1,2,3,4]:
                construct(int(n/q)+u,n,q);runs+=1
    print('PASS varied-arm witness tests',runs)
    print('Endpoint face certificates',[(n,j,endpoint_dual(int(n/j)+1,n,j))
                       for n in (2,3,4) for j in (Q(1,2),Q(1,3),Q(2,5))])
