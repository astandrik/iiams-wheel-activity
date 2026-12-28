"""Exact cross-checks for additional structural and complexity results.

These finite tests try to falsify implications. They never constitute
a proof of the asymptotic statements.
"""
from fractions import Fraction as Q
from itertools import combinations,product
from math import ceil
import random
from layers import totals,allocate,face,monotone_test
from families import combinations_with_repetition


def interval_lists(left,mark,cols,cuts,q,chains):
    # Each column is (low endpoint, high endpoint, integer mass).
    # One left row is one unit. Use the explicit list formulation, not a MIP.
    n=len(cols);m=len(left);best=None
    assert sum(z[2]for z in cols)==m
    for j,(lo,hi,weight) in enumerate(cols):
        rest=[[cols[i]for i in chain if i!=j]for chain in chains]
        V=[line[0][2]if line else 0 for line in rest]
        choices={lo,hi}|{t for i,t in enumerate(left)if i not in mark and lo<t<hi}
        for k in product(*(range(len(x)+1)for x in rest)):
            rem=len(mark)-sum(v*a for v,a in zip(V,k))
            if not 0<=rem<=weight:continue
            for z in choices:
                inc={}
                for t in range(1,max(left)+1):
                    pos=sum(i in mark and x>=t for i,x in enumerate(left))
                    neg=sum(i not in mark and x>=t for i,x in enumerate(left))
                    e=rem*int(z<t);f=(weight-rem)*int(z<t)
                    for a,w,chain in zip(k,V,rest):
                        e+=w*min(a,sum(y[0]<t for y in chain))
                        f+=w*max(0,sum(y[1]<t for y in chain)-a)
                    inc[t]=(1-q)*min(pos,e)-q*max(0,neg+f-m+len(mark))
                val=min(sum(v for t,v in inc.items()if t>c)for c in cuts)
                best=val if best is None else max(best,val)
    return best


def direct(left,mark,cols,cuts,q):
    ids=sorted(range(len(left)),key=lambda k:(k not in mark,-left[k] if k in mark else left[k]))
    best=None
    for y in product(*(range(a,b+1)for a,b,_ in cols)):
        expanded=sorted(v for v,(_,_,count) in zip(y,cols) for _ in range(count))
        z=min(sum((int(i in mark)-q)*max(0,left[i]-max(c,v)) for i,v in zip(ids,expanded))for c in cuts)
        best=z if best is None else max(best,z)
    return best


def chains_test():
    for seed in range(210):
        rng=random.Random(seed+10)
        M=rng.randint(1,3)
        cols=[];groups=[]
        for j in range(M):
            count=rng.randint(1,2)
            v=rng.randint(1,3)
            lows=sorted(rng.randint(0,5) for _ in range(count))
            highs=sorted(t+rng.randint(0,3)for t in lows)
            groups.append(list(range(len(cols),len(cols)+count)))
            cols.extend((a,b,v)for a,b in zip(lows,highs))
        m=sum(w for _,_,w in cols)
        left=[rng.randint(0,8)for _ in range(m)]
        marked={i for i in range(m) if rng.randint(0,1)}
        cuts=[0,2,4];q=Q(rng.randint(1,4),5)
        assert interval_lists(left,marked,cols,cuts,q,groups)==direct(left,marked,cols,cuts,q)
    print('PASS 210 ordered-list cases against all integer dates, 1 to 3 lists')


def containment(weights,q):
    p=1-q;l=len(weights);S=sum(weights)
    g=ceil(2/q); t=[2*l*v for v in weights]+[0]*l;T=max(t)
    h=2*S+2;L=2*q/p;B=q*(g*h-2*S)/p
    c=B+L*T+1
    Y=c+T+1;X=c+q*((1+g)*(Y-c)-S)/p
    gamma=(q*g-1)*h-2*q*S-p
    assert gamma>0 and B>h+1 and X>Y
    N=(g+2)*l;eta=min(q,gamma)/4
    tau=min(Q(1,8),eta/(8*N))
    intervals=[(c-B-L*v,c+v,False,v)for v in t]+[(c-h-1,c-h,True,0)]*(g*l)
    intervals.sort(key=lambda r:(r[0],-r[1]))
    lo=[a+(i+1)*tau/(N+1) for i,(a,b,k,z)in enumerate(intervals)]
    hi=[b-(i+1)*tau/(N+1) for i,(a,b,k,z)in enumerate(intervals)]
    assert all(lo[i]<lo[i+1]<hi[i+1]<hi[i] for i in range(N-1))
    assert min(lo)>0 and max(hi)<min(X,Y)
    count=0
    for sel in combinations(range(N),l):
        s=sum(intervals[i][3]for i in sel);k=sum(intervals[i][2]for i in sel)
        pred=(k==0 and s==l*S)
        pair=[]
        for start in [0,c]:
            D=p*sum(X-max(start,lo[j]) for j in sel)+eta-q*sum(Y-max(start,hi[j])for j in range(N) if j not in sel)
            pair.append(D)
        assert abs(pair[0]-(q*(s-l*S)-gamma*k+eta))<=N*tau
        assert abs(pair[1]-(q*(l*S-s)+eta))<=N*tau
        assert pred==(min(pair)>0)==(min(pair)>=0)
        count+=1
    return count


def unequal(n,q,short):
    p=1-q
    h=Q(2*n+1,n)if short else Q(2+int(max(1/p,1/q)))
    e=1 if short else int(h)-1
    A=n*h-e-2
    gamma=p*h-1;beta=1-q*(h-e)
    assert gamma>0 and 0<beta<=p and q*h>1 and A>0
    lam=(q*h+1)/gamma
    w=ceil(2+lam);a=ceil((2+lam)/(q*h-1))
    T=1
    while True:
        C=ceil(A*T/beta); d=ceil(p*(A+1)*T/q)-1
        if min(T,d)>w and A*T>1+q*h*n*w and q*C>lam*p*w:break
        T*=2
    eps=p*(A+1)*T-q*d
    early=p*(T+C)-q*((h-e-1)*(T+C)+(A-(h-e-1))*T+d)
    assert 0<eps<=q and 0<early==eps-A*T+beta*C<1
    assert lam*gamma-q*h==1
    assert early+lam*eps<min((q*h-1)*a,w)
    return 1


def equal_purification():
    # Identical intervals, real dates. Average random permutations of
    # integer endpoints, replace with a single rational conditional gain.
    for seed in range(300):
        rng=random.Random(100+seed)
        n=rng.randint(3,9)
        lo=rng.randint(0,4);hi=rng.randint(lo,8)
        x=[rng.randint(0,10)for _ in range(n)]
        starts=[0,1,3,5,8]
        y=[rng.randint(lo,hi)for _ in range(n)]
        flips=[0,None]+[rng.choice(starts[1:])for _ in range(n-2)]
        partners=[rng.sample(y,len(y)) for _ in range(7)]
        inside=0
        for i,t in enumerate(flips):
            def gain(c,v):return max(0,x[i]-max(c,v))
            def mean(c):return Q(sum(gain(c,row[i])for row in partners),len(partners))
            if t is None:w=hi
            elif t==0:w=lo
            else:w=min(hi,x[i]-mean(t)) if mean(t)>0 else hi
            assert lo<=w<=hi
            inside+=lo<w<hi
            for c in starts:
                if t!=None and c>=t:assert gain(c,w)>=mean(c)
                else:assert gain(c,w)<=mean(c)
        assert inside<=n-2
    print('PASS 300 conditional-mean replacements with five starts')


def boundary():
    x=dict(enumerate((1,1,3,3,3,3)));y=dict(enumerate((0,0,0,1,2,2)))
    # Share-one cut imposes only absence of positive unmarked edges.
    iv=face(x,y,[{0,1,5}],[1],1,1)
    for i in (0,1):iv[i]=(max(iv[i][0],1),iv[i][1])
    cols=[{j for j,v in y.items()if lo<=v<=hi}for lo,hi in iv.values()]
    assert cols==[{3},{3}]+[set(range(6))]*3+[set(range(4))]
    for i in range(7):
        for block in (set(range(i)),set(range(6-i,6))):
            assert sum(v<=block for v in cols)<=len(block)
    plan,hall=allocate(y,1,iv,1)
    assert not plan and hall['need']==2 and hall['capacity']==1
    print('PASS boundary counterexample with every prefix and suffix feasible')


if __name__=='__main__':
    boundary()
    equal_purification()
    print('PASS strict-containment selections',sum(containment(w,q)for w in [(1,),(1,1),(2,1),(1,2,3),(1,2,2)]for q in [Q(1,3),Q(1,2),Q(2,3)]))
    print('PASS unequal-arm constructions',sum(unequal(n,q,short)
        for n in range(2,26) for q,short in [(Q(1,2),True),(Q(1,2),False),(Q(1,5),False),(Q(5,6),False)]))
    chains_test()
