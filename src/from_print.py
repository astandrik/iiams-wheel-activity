"""Reconstruct selected totals using only the six printed Appendix D tables.

This path deliberately has no access to the raw inputs, panel, other Python
modules, stored results, or solver. The summaries in the paper are its inputs.
It checks implications, not provenance of those summaries.
"""
from collections import Counter
from pathlib import Path
from fractions import Fraction as F
from itertools import product
import re

HERE=Path(__file__).resolve().parents[1]/'article'/'cert'
def table(name):
    for line in (HERE/(name+'.tex')).read_text().splitlines():
        assert line.endswith('\\\\')
        yield [w.strip() for w in line[:-2].strip().split('&')]

def supplies():
    T,A=Counter(),Counter();Q=[Counter(),Counter()]
    for row in table('time-map'):
        for start in (0,5,10):
            t,n,a,r,s=map(int,row[start:start+5])
            assert t not in T
            T[t]=n;A[t]=a;Q[0][t]=r;Q[1][t]=s
    flag=[set(),set()];hard=[set(),set()]; x={}
    for cut,i,_,t,w,strict in table('return-map'):
        h=int(cut=='816')
        assert i not in x
        x[i]=int(t);flag[h].add(i)
        if strict=='yes':hard[h].add(i)
        assert int(w)==int(t)-int(cut)
    for h in [0,1]:
        assert Counter(x[i]for i in flag[h])==+Q[h]
    E=A.copy(); E[700]-=5;E[862]+=5
    assert len(T)==57 and sum(T.values())==78 and sum(A.values())==108
    slack=[18*(sum(z for v,z in T.items()if v>=t)-sum(u>=t for u in x.values()))-
           13*sum(z for v,z in E.items()if v>=t)for t in range(817,863)]
    assert (min(slack),817+slack.index(min(slack)),sum(slack))==(56,819,5116)
    return T,dict(R=A,E=E),flag,hard,x

def complement(T,marked):
    free=T.copy()
    free.subtract(marked)
    assert min(free.values())>=0
    return +free

def component(T,A,marks,c):
    left=sorted([s for s in marks.elements() for _ in range(18)],reverse=True)
    neg=sorted([s for s in complement(T,marks).elements() for _ in range(18)])
    right=sorted([s for s in A.elements()for _ in range(13)])
    assert len(left)+len(neg)==len(right)==1404
    gains=[max(0,v-max(c,w))for v,w in zip(left+neg,right)]
    return sum(gains[:len(left)]),sum(gains[len(left):])

def check_cases(T,controls,base,hard,x):
    row=[]
    for f,how,scenario in product((base,hard),('D','C'),('R','E')):
        X=T.copy();marked=[Counter(x[i]for i in m)for m in f]
        if how=='C':
            n=1 if scenario=='R'else 4
            X[700]-=n; X[862]+=n
            if scenario=='R':
                marked[0][715]+=1
            else:
                X[715]-=1;X[862]+=1;n+=1
            for v in marked:v[862]+=n
        for k,c in enumerate((700,816)):
            u,v=component(X,controls[scenario],marked[k],c)
            row.append(f'{u*100/(u+v):.2f}')
    assert row=='23.88 29.49 33.83 38.29 30.40 33.71 58.45 56.35 9.03 4.29 12.87 5.57 16.68 10.02 45.44 33.20'.split()
    print('PASS all 16 displayed maxima from binned inputs')

def price(T,controls,base,x):
    # Reconstruct the k-budget checks, recomputing the 32 subset prices
    # for each reported boundary and the previous day.
    cap=lambda t:min(862,max(700,t))
    moved=(715,199,397,104,None)
    yflags=(183,79,512,183,483)
    summary=[('both',3,720,773),('both',4,633,665),('both',5,622,665),
             ('treated',3,420,458),('named',3,618,656)]
    def value(policy,k,d,h):
        c=(700,816)[h]
        A=controls['R'].copy()
        for v in yflags:
            A[700]-=1
            A[cap(v+d)if policy=='both'else 862]+=1
        best=None
        for mask in product((0,1),repeat=5):
            if sum(mask)>k or (policy=='named' and mask[4]):continue
            X=T.copy();marks=Counter(x[i]for i in base[h])
            for use,v in zip(mask,moved):
                if use:
                    u=cap(v+d) if v else 862
                    X[cap(v or 1)]-=1;X[u]+=1
                    if u>c:marks[u]+=1
            u,v=component(X,A,marks,c)
            if best is None or u-v>best:best=u-v
        return best
    for p,k,w,z in summary:
        for i,d in enumerate((w,z)):
            assert value(p,k,d-1,i)<0<=value(p,k,d,i)
    assert [value('both',2,862,i)for i in [0,1]]==[-2097,-688]
    assert value('both',3,720,0)==0 and value('both',3,721,0)==13
    print('PASS printed delay table at breakpoints and adjacent days')

def read_assignments():
    answer={}
    for kind in ('free','fixed'):
        for name,i,text in table('reserve-'+kind):
            if name:
                current=answer.setdefault(name,{})
            assert i not in current
            items=[(700+int(v),int(w))for v,w in re.findall(r'(\d+)\((\d+)\)',text)]
            assert sum(w for _,w in items)==18
            current[i]=items
    return answer

def no_loss(T,A,M,c):
    # Force zero unmatched control excess and maximize the marked contribution.
    # The lists here have explicitly expanded masses.
    z=sorted([d for d in M.elements()for _ in range(18)])
    u=sorted([d for d in complement(T,M).elements()for _ in range(18)])
    k=0
    for v in sorted([d for d in A.elements()for _ in range(13)],reverse=True):
        if u and u[-1]>=v:u.pop()
        else:
            s=z.pop()
            assert s>=v
            k+=s-v
    assert not u and not z and c==700
    return k

def audit_scores(T,controls,base,x):
    records=list(table('activation-map'))
    for j,(_,i,c,t,e,side)in enumerate(records):
        assert x.setdefault(i,int(t))==int(t)
        if j:assert F(records[j-1][4])<F(e)
    edits=list(table('edits-map')); pairs=read_assignments()
    tasks=[('R free',11,-363,(1509,1758)),('E free',7,-220,(2153,1436)),
           ('R fixed',12,-730,(3336,1728)),('E fixed',9,-567,(2699,1842))]
    for task,(name,stop,limit,answer) in enumerate(tasks):
        con=name[0];A=controls[con]
        r=records[stop-1]
        assert r[-1]=='open' and edits[2*task][0]==r[1]
        a,b,c,d,e=(int(z) for z in edits[2*task][2:])
        u,v,w,p,q=(int(z) for z in edits[2*task+1][2:])
        allowance=F(r[4])*2000000000
        assert min(b,c)-min(a,d,e)==2*allowance and a-min(d,e)<=2*allowance
        assert min(v,w)<u<=min(p,q)
        assert max(abs(i-j)for i,j in zip((a,b,c,d,e),(u,v,w,p,q)))==allowance+1
        flags=[set(r)for r in base]
        for _,i,c,t,_,_ in records[:stop-1]:flags[int(c=='816')].add(i)
        if name=='R fixed':
            bound=2*no_loss(T,A,Counter(x[i]for i in flags[0]),700)-35276
        elif name=='E fixed':
            bound=24899-2*component(T,A,Counter(x[i]for i in flags[0]),700)[1]
        else:
            h=int(con=='E')
            m=Counter(x[i]for i in flags[h])
            a1,b1=component(T,A,m,(700,816)[h])
            bound=a1-b1
        assert bound==limit<0
        flags[int(r[2]=='816')].add(r[1])
        tagged=flags[0]|flags[1]
        residual=T.copy()
        cols=Counter({k:v*13 for k,v in A.items()})
        edges=[]
        assert set(pairs[name])<=tagged
        for i in tagged:
            residual[x[i]]-=1
            for y,n in pairs[name].get(i,[(700,18)]):
                cols[y]-=n
                edges.extend([(i,x[i],y)]*n)
        assert min(residual.values())>=0 and min(cols.values())>=0
        X=sorted(t for t in residual.elements()for _ in range(18))
        edges.extend((None,t,y)for t,y in zip(X,sorted(cols.elements()),strict=True))
        assert len(edges)==1404
        for h,c in enumerate((700,816)):
            P=sum(max(0,v-max(c,y))for i,v,y in edges)
            U=sum(max(0,v-max(c,y))for i,v,y in edges if i in flags[h])
            U0=sum(max(0,v-max(c,y))for i,v,y in edges if i in base[h])
            assert 2*U-P==answer[h]>0
            if name.endswith('fixed'):
                target=[35276,13002] if con=='R'else [24899,10012]
                assert P==target[h] and U0==[8424,3834][h]
    print('PASS four open thresholds from printed counts, marks, edits and compressed assignments')

if __name__=='__main__':
    T,controls,base,hard,x=supplies()
    check_cases(T,controls,base,hard,x)
    price(T,controls,base,x)
    audit_scores(T,controls,base,x)
