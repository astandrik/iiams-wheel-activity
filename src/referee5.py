"""Independent small instances for Theorem 5 and its unequal-goals boundary.

No imports from the study, no optimizer. Compare the profile of every integral
transport table with a list-prefix calculation. For the two-cut continuous
tests we maximize the lower envelope on every edge of the unit boxes.
"""
from itertools import product
from fractions import Fraction as F
from functools import lru_cache
import random


@lru_cache(None)
def flow_vertices(supply, demand):
    """Enumerate every integer table (in particular every vertex)."""
    if not supply:
        assert not sum(demand)
        return ((),)
    if len(supply)==1:
        return ((demand,),)
    out=[]
    for line in product(*[range(min(supply[0],d)+1) for d in demand]):
        if sum(line)!=supply[0]:
            continue
        rem=tuple(d-u for d,u in zip(demand,line))
        for suffix in flow_vertices(supply[1:],rem):
            out.append((line,)+suffix)
    return tuple(out)


def peak(a,b):
    """Exact maximum of the minimum of two affine objectives on an edge."""
    value=max(min(a),min(b))
    s=a[0]-a[1]
    t=b[0]-b[1]
    if s*t<0:
        value=max(value,a[0]+F(s,s-t)*(b[0]-a[0]))
    return value


def raw_scores(matrix,X,J,ys,cuts,nums,den):
    return tuple(sum(matrix[i][j]*(den*J[i]-num)*max(0,min(x-c,x-y))
           for i,x in enumerate(X) for j,y in enumerate(ys))
           for c,num in zip(cuts,nums))


def direct(mu,nu,X,J,I,cuts,nums,den,continuous):
    tables=flow_vertices(mu,nu)
    values={}
    count=0
    best=None
    for ys in product(*(range(a,b+1) for a,b in I)):
        vec=[raw_scores(flow,X,J,ys,cuts,nums,den)for flow in tables]
        count+=len(vec)
        # If each marginal maximum is attained by one common table,
        # randomization cannot improve on that point, even for max-min.
        bound=tuple(map(max,zip(*vec)))
        assert bound in vec,(ys,bound)
        if best is None or min(bound)>best:
            best=min(bound)
        if not continuous:continue
        values[ys]=vec
        # At a fixed continuous clock profile the rearrangement lemma
        # gives an integral maximizing table for these scaled masses.
        # For each integral table the maximum of the lower envelope
        # of two affine scores on a box occurs on an edge or at a vertex.
        for j,(low,_)in enumerate(I):
            if ys[j]==low:continue
            prev=ys[:j]+(ys[j]-1,)+ys[j+1:]
            for a,b in zip(values[prev],vec):
                best=max(best,peak(a,b))
    return best,count


def expanded_order(mu,X,J):
    order=sorted(range(len(X)),key=lambda i:(-J[i],-X[i] if J[i] else X[i]))
    return [i for i in order for _ in range(mu[i])]


def list_score(mu,nu,X,J,I,cuts,nums,den,chains,continuous):
    """Implement the counts with a distinguished rank, independent of the flow scan."""
    homogeneous=len(set(nu))==1
    assert homogeneous or len(set(nums))==1
    a=sum(m*s for m,s in zip(mu,J))
    seq=expanded_order(mu,X,J)
    n=len(nu)
    best=None
    for j in range(n):
        remaining=[[u for u in line if u!=j]for line in chains]
        for ks in product(*(range(len(g)+1)for g in remaining)):
            p=sum(nu[u]for chain,k in zip(remaining,ks)for u in chain[:k])
            r=a-p
            if not 0<=r<=nu[j]:continue
            # For a uniform arm p is unique when the rank straddles both labels.
            if homogeneous and 0<r<nu[j]:assert p==a//nu[j]*nu[j]
            if not homogeneous:
                test={I[j][0],I[j][1]}|{x for x,s in zip(X,J) if not s and I[j][0]<x<I[j][1]}
            else:
                test={I[j][0],I[j][1]}|{x for x in (*X,*cuts)if I[j][0]<x<I[j][1]}
            pure_pos=seq[:p];pure_neg=seq[p+nu[j]:]
            mixed=seq[p:p+nu[j]]
            assert all(J[i] for i in pure_pos) and not any(J[i] for i in pure_neg)
            low=[I[u][0]for g,k in zip(remaining,ks) for u in g[:k]for _ in range(nu[u])]
            high=[I[u][1]for g,k in zip(remaining,ks) for u in g[k:]for _ in range(nu[u])]
            constant=[]
            for cut,num in zip(cuts,nums):
                w=0
                for t in range(cut+1,max(X)+1):
                    m=sum(X[i]>=t for i in pure_pos)
                    v=sum(X[i]>=t for i in pure_neg)
                    uval=min(m,sum(y<t for y in low))
                    vval=max(0,v+sum(y<t for y in high)-len(pure_neg))
                    w+=(den-num)*uval-num*vval
                constant.append(w)
            def zscore(z):
                return tuple(v+sum((den*J[i]-q)*max(0,X[i]-max(c,z))for i in mixed)
                             for c,q,v in zip(cuts,nums,constant))
            test=sorted(test)
            vals=list(map(zscore,test))
            local=max(map(min,vals))
            for ix,(s,t)in enumerate(zip(vals,vals[1:])):
                if len(set(nums))==1:continue
                if continuous:local=max(local,peak(s,t))
                else:
                    # Rounding is tested by explicit integer evaluation for tiny instances.
                    local=max(local,*[min(zscore(z))for z in range(test[ix],test[ix+1]+1)])
            if best is None or local>best:best=local
    return best


def experiment(seed,variant):
    rng=random.Random(13+seed*73)
    n=rng.randint(2,3)
    nu=tuple(rng.randint(1,3)for _ in range(n))if variant==0 else (rng.randint(1,3),)*n
    W=sum(nu)
    cutoffs=[0]+sorted(rng.sample(range(1,W),rng.randint(1,min(3,W-1))))+[W]
    mu=tuple(y-x for x,y in zip(cutoffs,cutoffs[1:]))
    m=len(mu)
    X=[rng.randint(0,9)for _ in range(m)]
    J=[rng.randint(0,1)for _ in range(m)]
    chains=[]
    I=[None]*n
    for weight in sorted(set(nu)):
        for j,z in enumerate(nu):
            if z!=weight:continue
            if chains and nu[chains[-1][0]]==weight and rng.randrange(3):
                chains[-1].append(j)
            else:chains.append([j])
    for g in chains:
        v=sorted(rng.randint(0,4)for _ in g)
        u=sorted(a+rng.randint(0,3)for a in v)
        for j,a,b in zip(g,v,u):I[j]=(a,b)
    nums=rng.sample(range(1,11),2)
    cuts=[0,2]
    if variant==0:
        nums=[nums[0]]*3
        cuts=[0,1,3]
    # Enforce positive total on the entire box on alternate seeds.
    if seed%2==0:X[-1]=max(max(b for a,b in I),max(cuts))+1
    args=(mu,nu,X,J,I,cuts,nums,11)
    exact,count=direct(*args,variant==2)
    candidate=list_score(*args,chains,variant==2)
    assert exact==candidate,(seed,variant,args,candidate,exact)
    return count


def edge_example():
    X=[5,5,5,14]
    labels=[1,1,1,0]
    matrices=flow_vertices((1,1,1,1),(2,2))
    results=[]
    for qs in [(F(13,25),F(11,23)),(F(519,1000),F(477,1000))]:
        for z in [1,2,3]:
            scores=[raw_scores(M,X,labels,[0,z],[0,1],qs,1)for M in matrices]
            maxima=tuple(map(max,zip(*scores)))
            assert maxima in scores
            assert (min(maxima)>=0)==(z==2)
            if qs[0]==F(13,25)and z==2:assert maxima==(0,0)
            if qs[0]==F(519,1000)and z==2:assert min(maxima)>0
            results.append([str(v)for v in maxima])
    return results


def solve(variant):
    numbers=[experiment(seed,variant)for seed in range(150)]
    return dict(kind=variant,cases=len(numbers),tables=sum(numbers))


if __name__=='__main__':
    print('Endpoint failure with unequal targets',edge_example())
    for v in (0,1,2):print('PASS',solve(v))
