"""Exhaustive fixed-calendar tests and constructed necessity examples."""
from itertools import combinations_with_replacement, permutations, product
from fractions import Fraction as F
from math import gcd,ceil
from collections import Counter
from layers import allocate, face, evaluate, order_plan, totals, monotone_test


def plans(m,n,a,b):
    # Only used for 3x3, 2x3 and 3x2. Enumerate all integer flows,
    # independently, by permuting the expanded side.
    seq=[i for i in range(m)for _ in range(a)]
    result=set()
    for right in set(permutations([j for j in range(n)for _ in range(b)])):
        result.add(tuple(sorted((i,j,k)for (i,j),k in Counter(zip(seq,right)).items())))
    return sorted(result)


def exhaustive(m,n):
    a=n//gcd(n,m);b=m//gcd(n,m)
    perms=plans(m,n,a,b)
    marks=[{i for i in range(m)if r>>i&1}for r in range(2**m)]
    yes=no=ident=0
    for left in combinations_with_replacement(range(4),m):
        x=dict(enumerate(left))
        for right in combinations_with_replacement(range(4),n):
            y=dict(enumerate(right))
            data={}
            for c,markix in product((0,1),range(len(marks))):
                mark=marks[markix]
                uv=[evaluate(x,y,mark,c,p)for p in perms]
                best=(max(u for u,v in uv),min(v for u,v in uv))
                assert best==totals(x,y,mark,c,a,b)
                assert best==evaluate(x,y,mark,c,order_plan(x,y,mark,a,b))
                data[c,markix]=(best,{j for j,v in enumerate(uv)if v==best})
            for i,j in product(range(len(marks)),repeat=2):
                iv=face(x,y,[marks[i],marks[j]],(0,1),a,b)
                edges,fail=allocate(y,b,iv,a)
                gold=data[0,i][1]&data[1,j][1]
                assert bool(edges)==bool(gold)==monotone_test(y,b,iv,a)
                if edges:
                    yes+=1
                    assert tuple(sorted(edges))in [perms[rank]for rank in gold]
                else:
                    no+=1
                    bad=fail['rows']
                    neighbors={v for row in bad for v in y if iv[row][0]<=y[v]<=iv[row][1]}
                    assert len(bad)*a>len(neighbors)*b
                if i==j:
                    ident+=1;assert edges
    return dict(m=m,n=n,flows=len(perms),yes=yes,no=no,stable=ident)


def mass_test():
    # Fixed scaled row mass a and column mass b. The code specializes the
    # general criterion to uniform arms. All knots on the integer grid.
    cases=0;possible=0;integer_witnesses=0
    for m in range(2,10):
        for n in range(1,11):
            a=n//gcd(n,m); b=m//gcd(n,m)
            for k in range(1,m):
                cut=k*a
                if cut%b==0:continue
                j=cut//b
                ov=[max(0,min((i+1)*a,(j+1)*b)-max(i*a,j*b))for i in range(m)]
                d=sum(ov[k:]);h=ov[-1];L=j*b
                prefixes=sorted(set(sum(ov[:p])for p in range(1,k+1))-{0})
                for q in (F(1,4),F(1,2),F(2,3),F(3,4)):
                    cases+=1
                    qualifying=[p for p in prefixes if q*h<(1-q)*p<q*d]
                    if n>=m:assert bool(qualifying)==(m-k>=2 and F(cut%b,b)<q)
                    # Unrelated small-duration checks for signs requiring an interior.
                    for right_max in (2,3,6):
                        def f(vals,t):
                            return sum((int(i<k)-q)*w*max(0,x-t) for i,(x,w) in enumerate(zip(vals,ov)))
                        for high in range(1,k+1):
                            vals=[right_max]*high+[0]*(k-high)+[1]*(m-k-1)+[right_max+1]
                            # Count mass at earlier and later controls explicitly.
                            extra=sum((int(i<k)-q)*(min(a,max(0,L-i*a))*xx+
                               min(a,max(0,(i+1)*a-L-b))*max(xx-right_max,0))for i,xx in enumerate(vals))
                            scores=[f(vals,t)+extra for t in range(right_max+1)]
                            for pred in (lambda z:z>=0, lambda z:z>0):
                                if pred(max(scores)) and not pred(max(scores[0],scores[-1])):
                                    assert qualifying;integer_witnesses+=1
                    for p in qualifying:
                        possible+=1
                        dp=(1-q)*p-q*h;dm=q*d-(1-q)*p
                        T=1+int(q*a/min(dp,dm))
                        B=2*T;H=B+ceil(((1-q)*L*B+dp*T)/(q*a))-1
                        end=next(i for i in range(1,k+1)if sum(ov[:i])==p)
                        X=dict(enumerate([B]*end+[0]*(k-end)+[T]*(m-k-1)+[H]))
                        assert H>B
                        def price(at):
                            Y=dict(enumerate([0]*j+[at]+[B]*(n-j-1)))
                            M=set(range(k))
                            u,v=evaluate(X,Y,M,0,order_plan(X,Y,M,a,b))
                            return u-q*(u+v)
                        assert price(T)>0>max(price(0),price(B))
    return dict(orders=cases,prefix_witnesses=possible,endpoint_failures=integer_witnesses)


def bad_columns():
    # The h=6 family has all control clocks interior even for real choices.
    # Here verify the witness and the argument's directional constants.
    for n in range(2,52):
        a=6*(n-1)-1;c=8*a+1;d=4*(a+1)-1
        x=[c+4]*a+[c+4,c+d]+[1]*5
        flags=[{a},set(range(a+1))]
        assert len(x)==6*n and 8*a-1>6*n
        edges=[(i,0,1)for i in [a]+list(range(a+2,a+7))]
        edges.extend((i,1+j//6,1)for j,i in enumerate(list(range(a))+[a+1]))
        y=dict.fromkeys(range(n),c);y[0]=1
        assert set(Counter(j for _,j,_ in edges).values())=={6}
        for cut,mark in zip((0,c),flags):
            u,v=evaluate(x,y,mark,cut,edges)
            assert u-v==1
    return 50

if __name__=='__main__':
    for dims in [(3,3),(2,3),(3,2)]:print('Common-face tests',exhaustive(*dims),flush=True)
    print('Mass criterion',mass_test(),flush=True)
    print('Monotone-switch all-interior witnesses',bad_columns())
