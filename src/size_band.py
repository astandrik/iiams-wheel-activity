"""Check the fixed-size theorem independently of the algebra in the manuscript.

Includes three checks: an integer search over the two count variables, a
comparison with the one-band formula, and exact transportation upper certificates
for every exposed boundary class of selected small continuous instances.
"""
from fractions import Fraction as Q
from math import floor, ceil, gcd, lcm
from itertools import product
from pathlib import Path
import csv,json,sys


def band(m,n,q):
    h=Q(m,n)
    if 2*q<=1:return q*h>1
    v=1/(1-q);s=floor(v)
    return h>v and not (1+(s-1)/q<=h<=(s+1+v)/2)


def search(m,n,a,b):
    # q=a/b. Integer test of the existence of counts, without any
    # canonical choice, floors of qh, or forbidden-band formula.
    if a*m<=b*n:return False
    for k in range(1,m+1):
        if b*n*k>=a*m:break
        for e in range(m-k+1):
            if b*n*k<=a*(m-n*e):continue
            spare=max(0,n*(k+e)-m)
            if (b-a)*(m-spare)>b*n:return True
            # Increasing e can only decrease the last left side.
            break
    return False


def construct(m,n,q):
    p=1-q;h=Q(m,n)
    assert q*h>1 and p*h>1
    if 2*q<=1:
        k,e=1,floor(h)-1
    else:
        k=ceil(q*h)-1;e=floor(h-k/q)+1
    A=m-k-e-1
    rho=max(Q(0),k+e-h)
    beta=k-q*max(k,h-e)
    gamma=p*(h-rho)-1
    assert A>0 and 1<=e<h and k<q*h and beta>0 and gamma>0
    C=A/beta;c=1+C
    d0=p*(A+k)/q
    lam=(q*h+1)/gamma
    w=min(Q(1),d0,A/(lam*p*(e-rho)))/2
    eps=min(q*(d0-w),min(q*h-k,w)/(1+lam))/2
    b=c+w; d=d0-eps/q
    assert 0<w<1 and w<d and 0<eps
    # Rows are constant-positive, switches, constant-negative-long, short.
    counts=[k,A,1,e];ends=[c+1,c+1,c+d,Q(1)]
    lower=[k,max(Q(0),h-k-e),0,min(Q(e),h-k)]
    assert sum(lower)==h and all(0<=v<=z for v,z in zip(lower,counts))
    assert (1+lam)*eps<min(q*h-k,w)
    assert max(beta*C,lam*p*w*(e-rho))<=A==C*beta
    assert k-2*q*h+q*e<0 and beta-q*(e-rho)==k-q*h
    assert all(y>b for y in ends[:3])
    def gain(i,cut,y):
        return (int(i==0 or (cut==c and i==1))-q)*max(0,ends[i]-max(cut,y))
    for cut in (0,c):
        at=sum(v*gain(i,cut,1)+(counts[i]-v)*gain(i,cut,c) for i,v in enumerate(lower))
        assert at==eps,(at,eps,m,n,q)
    dates=[Q(0),Q(1),c,b]
    cols=[[gain(i,0,t)+lam*gain(i,c,t) for i in range(4)] for t in dates]
    return counts,dates,ends,lam,eps,lower,cols


def potentials(matrix):
    # Each row potential vector u defines a feasible dual when each column
    # potential is max_i(c_ij-u_i). We only need upper certificates, not
    # proof that our enumeration finds the best possible dual.
    candidates=set()
    def complete(labels):
        if len(labels)==4:
            candidates.add(tuple(labels[i] for i in range(4)))
            return
        for i in range(4):
            if i in labels:continue
            for j in labels:
                for t in range(4):
                    complete({**labels,i:labels[j]+matrix[t][i]-matrix[t][j]})
    complete({0:0})
    ans=[]
    for u in sorted(candidates):
        v=tuple(max(c-z for c,z in zip(col,u))for col in matrix)
        assert all(u[i]+v[t]>=matrix[t][i] for i in range(4)for t in range(4))
        ans.append((u,v))
    return ans


def boundary(m,n,q):
    counts,knots,ends,lam,eps,allocation,cost=construct(m,n,q)
    scale=lcm(*(c.denominator for col in cost for c in col))
    matrix=[[int(c*scale)for c in col]for col in cost]
    assert all(matrix[t][i]==scale*cost[t][i] for t,i in product(range(4),repeat=2))
    pairs=potentials(matrix)
    use=[(n*sum(z*x for z,x in zip(u,counts)),u,v)for u,v in pairs]
    certs=[]
    # A maximizer with any endpoint has each free date at a breakpoint:
    # fix the coupling first, then maximize a piecewise affine function
    # on the same face. All columns share the interval and capacity.
    for zeros in range(n+1):
        for lows in range(n+1-zeros):
            for middles in range(n+1-zeros-lows):
                highs=n-zeros-lows-middles
                if zeros+highs==0:continue
                profile=(zeros,lows,middles,highs)
                score,u,v=min((base+m*sum(k*t for k,t in zip(profile,v)),u,v)for base,u,v in use)
                assert score<0,(m,n,q,profile,score)
                certs.append(dict(counts=profile,row=u,column=v,upper=score))
    return {'m':m,'n':n,'q':str(q),'rows':counts,'dates':list(map(str,knots)),
            'ends':list(map(str,ends)),'lambda':str(lam),'slack':str(eps),
            'column_one':list(map(str,allocation)),'price_scale':scale,'prices':matrix,
            'dual':certs}


def counts_grid():
    total=yes=hits=low=high=0
    for b in range(2,22):
        for a in range(1,b):
            if gcd(a,b)!=1:continue
            q=Q(a,b)
            for n in range(2,15):
                for m in range(1,13*n+1):
                    total+=1
                    ok=search(m,n,a,b)
                    p=1-q; h=Q(m,n)
                    if q*h==1: hits+=1
                    if 2*q>1:
                        v=1/p; s=floor(v)
                        if h==1+(s-1)/q:low+=1
                        if h==(s+1+v)/2:high+=1
                    assert band(m,n,q)==ok,(m,n,q)
                    if ok:
                        yes+=1
                        if m in (26,27,28) or (total%37)==0:construct(m,n,q)
    print('PASS count-grid equivalence',total,'yes',yes,'no',total-yes,'qh=1',hits,'left ties',low,'right ties',high)


def illustration():
    # Independently evaluate both signed scores of the actual ten-column
    # example, before and after restoring the late margin at fixed dates.
    q=Q(3,5)
    c,w,eps=Q(117,2),Q(1,2),Q(1,260)
    ends=(c+1,c+1,c+16-eps/q,Q(1))
    def eval_at(raised,swapped):
        cols=[(1,[10,0,0,17]),(c+w*raised,[0,17-swapped,10,swapped]),
              (c,[0,24+swapped,0,3-swapped])]+[(c,[0,27,0,0])]*7
        assert len(cols)==10 and all(sum(m)==27 and min(m)>=0 for y,m in cols)
        assert [sum(m[i]for y,m in cols)for i in range(4)]==[10,230,10,20]
        return tuple(sum(Q(u,10)*(int(i==0 or (i==1 and cut==c))-q)
                         *max(0,ends[i]-max(y,cut))
                         for y,m in cols for i,u in enumerate(m))for cut in (0,c))
    assert eval_at(0,0)==(eps,eps)
    assert eval_at(1,0)==(eps+Q(81,100),eps-Q(1,25))
    assert eval_at(1,2)==(eps+Q(3,4),eps)
    for m,cut,width,lam,tol in [(26,576,Q(115,256),64,Q(23,6656)),(28,61,Q(50,201),67,Q(25,13668))]:
        r=construct(m,10,q)
        assert r[1]==[0,1,cut,cut+width] and r[3:5]==(lam,tol)
    print('PASS examples 26, 27, 28 and exact one-fifth transfer at fixed dates')


def run():
    illustration()
    counts_grid()
    target=Q(3,5)
    assert [band(m,10,target) for m in [25,26,27,28]]==[False,True,False,True]
    assert not band(8,3,target) and not band(11,4,target)
    examples=[(5,2,Q(1,2)),(7,3,Q(1,2)),(9,4,Q(1,2)),(7,2,Q(1,3)),
              (6,2,Q(2,5)),(26,10,target),(28,10,target),(9,2,Q(3,4)),
              (23,2,Q(10,11)),(13,5,Q(4,7))]
    data=[]
    for m,n,q in examples:
        case=boundary(m,n,q)
        print('PASS faces',m,n,q,len(case['dual']),'largest upper',
              Q(max(x['upper']for x in case['dual']),n*case['price_scale']))
        data.append(case)
    return data


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    obj=run()
    cfile=Path(__file__).resolve().parents[1]/'certificates'/'size-map.csv'
    expected=[['m','n','q','forced_interior_possible']]
    for a,b in [(1,2),(3,5),(2,3)]:
        for m in range(19,34):
            z=search(m,10,a,b)
            assert z==band(m,10,Q(a,b))
            expected.append(list(map(str,[m,10,Q(a,b),int(z)])))
    if sys.argv[1:]==['--write']:
        with cfile.open('w',newline='')as f:csv.writer(f,lineterminator='\n').writerows(expected)
    assert list(csv.reader(cfile.open()))==expected
    path=Path(__file__).resolve().parents[1]/'certificates'/'band.json'
    if len(sys.argv)==2 and sys.argv[1]=='--write':
        path.write_text(json.dumps(obj,indent=1,sort_keys=True)+'\n')
    else:
        assert json.loads(path.read_text())==json.loads(json.dumps(obj))
        print('PASS exact size certificates',sum(len(z['dual'])for z in obj))
