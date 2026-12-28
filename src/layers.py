"""Upper bounds and common optimizers on a finite calendar. Standard library only."""
from collections import Counter
from fractions import Fraction as Q


def totals(x, y, marked, start, a, b):
    """Return sharp marked maximum and unmarked minimum by survival layers."""
    mass=len(x)*a
    assert len(y)*b==mass and marked<=x.keys()
    m=Counter(x[i] for i in marked)
    n=Counter(x[i] for i in x.keys()-marked)
    z=Counter(y.values())
    M=N=Y=um=vn=0
    for t in range(max(max(x.values()),max(y.values())),start,-1):
        M+=a*m[t];N+=a*n[t];Y+=b*z[t]
        um+=min(M,mass-Y)
        vn+=max(0,N-Y)
    return um,vn


def profile(x,y,marks,start,a,b):
    U,V=totals(x,y,marks,start,a,b)
    Z=a*sum(max(t-start,0) for t in x.values())-b*sum(max(t-start,0) for t in y.values())
    assert U+V>=Z>0
    return U,V,Z,Q(U,U+V)


def evaluate(x,y,marked,start,edges):
    u=v=0
    for i,j,w in edges:
        gain=w*max(0,x[i]-max(start,y[j]))
        if i in marked:u+=gain
        else:v+=gain
    return u,v


def face(x,y,marks,starts,a,b):
    """Return a coordinate interval per treated row for simultaneous layer equality.

    i may use exactly those j with lo[i] <= y[j] <= hi[i]. A missing interval
    is a proof of impossibility. All clocks are clipped to a common cap.
    """
    mass=len(x)*a
    assert len(y)*b==mass
    cap=max(max(x.values()),max(y.values()))
    lo={i:0 for i in x}
    hi={i:cap for i in x}
    for start,marked in zip(starts,marks,strict=True):
        for t in range(start+1,cap+1):
            M={i for i in marked if x[i]>=t}
            N={i for i in x if i not in marked and x[i]>=t}
            low=b*sum(d<t for d in y.values())
            high=mass-low
            for i in x:
                if (a*len(M)<=low and i in M) or (a*len(N)>=high and i not in N):
                    hi[i]=min(hi[i],t-1)
                if (a*len(M)>=low and i not in M) or (a*len(N)<=high and i in N):
                    lo[i]=max(lo[i],t)
    return {i:(lo[i],hi[i]) for i in x}


def allocate(y,b,intervals,a):
    """Earliest deadline first, or an explicit interval violation.

    The fallback enumerates blocks of distinct control days, including empty
    neighborhoods. Equal-day columns are retained in positive certificates.
    """
    remain=dict.fromkeys(intervals,a)
    edges=[]
    for j,v in sorted(y.items(),key=lambda kv:(kv[1],kv[0])):
        avail=b
        for deadline,i in sorted((r,i)for i,(l,r)in intervals.items()if remain[i] and l<=v<=r):
            w=min(avail,remain[i])
            if w:
                edges.append((i,j,w));remain[i]-=w;avail-=w
            if not avail:break
        if avail:break
    if not any(remain.values()):
        check_flow(edges,intervals.keys(),y,a,b)
        return edges,None
    days=sorted(set(y.values()))
    bounds={}
    for i,(low,high) in intervals.items():
        ok=[v for v in days if low<=v<=high]
        if not ok:return [],dict(start=None,end=None,rows=[i],need=a,capacity=0)
        bounds[i]=(min(ok),max(ok))
    for l in days:
        for r in days:
            if r<l:continue
            need=sorted(i for i,(u,v)in bounds.items() if l<=u<=v<=r)
            cap=b*sum(l<=d<=r for d in y.values())
            if len(need)*a>cap:
                return [],dict(start=l,end=r,rows=need,need=len(need)*a,capacity=cap)
    raise AssertionError('EDF failed without a Hall obstruction')


def check_flow(edges,left,right,a,b):
    rr=Counter();cc=Counter()
    for i,j,w in edges:
        assert w>0
        rr[i]+=w;cc[j]+=w
    assert rr==dict.fromkeys(left,a) and cc==dict.fromkeys(right,b)


def order_plan(x,y,marked,a,b):
    left=sorted(x,key=lambda i:(i not in marked,-x[i] if i in marked else x[i],i))
    right=sorted(y,key=lambda j:(y[j],j))
    i=j=0;p=a;q=b;edges=[]
    while i<len(left):
        w=min(p,q)
        edges.append((left[i],right[j],w))
        p-=w;q-=w
        if not p:i+=1;p=a
        if not q:j+=1;q=b
    check_flow(edges,x,y,a,b)
    return edges



def monotone_test(y,b,intervals,a):
    """Test coattainment when BOTH sets of layer equalities are imposed.

    Use endpoints in the order of the *actual discrete column slots*.
    Empty neighborhoods must be rejected before applying the order test.
    """
    dates=sorted(y.values())
    from bisect import bisect_left,bisect_right
    bounds=[]
    for i,(lo,hi) in intervals.items():
        L=bisect_left(dates,lo);R=bisect_right(dates,hi)
        if L>=R:return False
        bounds.append((L,R,i))
    bounds.sort()
    assert all(r1<=r2 for (_,r1,_),(_,r2,_)in zip(bounds,bounds[1:]))
    return all(L*b<=k*a and (k+1)*a<=R*b for k,(L,R,i) in enumerate(bounds))
