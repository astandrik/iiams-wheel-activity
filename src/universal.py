"""Exact worst pairing over the face of simultaneous baseline optimizers.

Restrict edges once using Theorem 2. For each admissible prefix of score edits,
minimize the marked contribution in a single window. All capacities and costs
are integral. Dual prices prove the lower bounds for fractional plans too.
The standalone validator checks the emitted proof without using this solver.
"""
from collections import Counter
from functools import lru_cache
from heapq import heappop,heappush
from pathlib import Path
from fractions import Fraction as F
import json,sys
from frozen import gates,decimal
from study import ROOT,read_panel,clocks
from layers import face,totals

def minimum(rows,dates,edges):
    """Bipartite min cost flow. Edges are (row, day, integer cost) triples."""
    total=sum(dates.values())
    assert total==18*len(rows)==1404
    a={i:2+r for r,i in enumerate(rows)}
    b={t:2+len(rows)+r for r,t in enumerate(dates)}
    size=len(rows)+len(dates)+2
    graph=[[]for _ in range(size)]
    def link(i,j,u,c):
        ahead=[j,u,c,len(graph[j])]
        back=[i,0,-c,len(graph[i])]
        graph[i].append(ahead)
        graph[j].append(back)
        return back
    for i in rows:link(0,a[i],18,0)
    for t,z in dates.items():link(b[t],1,z,0)
    arcs=[(i,t,c,link(a[i],b[t],total+1,c))for i,t,c in edges]
    price=[0]*size
    while total:
        steps=[None]*size
        dist=[10**15]*size
        dist[0]=0
        queue=[(0,0)]
        while queue:
            d,i=heappop(queue)
            if d!=dist[i]:continue
            if i==1:break
            for arc in graph[i]:
                j,cap,c,k=arc
                if not cap:continue
                nd=d+c+price[i]-price[j]
                assert nd>=d
                if nd<dist[j]:
                    steps[j]=(i,arc)
                    dist[j]=nd
                    heappush(queue,(nd,j))
        assert steps[1] is not None
        price=[p+min(d,dist[1])for p,d in zip(price,dist)]
        amount=total
        j=1
        while j:
            i,arc=steps[j]
            amount=min(amount,arc[1])
            j=i
        assert amount>0
        j=1
        while j:
            i,arc=steps[j]
            arc[1]-=amount
            graph[j][arc[3]][1]+=amount
            j=i
        total-=amount
    left={i:-price[u]for i,u in a.items()}
    right={t:price[u]for t,u in b.items()}
    lower=18*sum(left.values())+sum(z*right[t]for t,z in dates.items())
    assert all(left[i]+right[t]<=c for i,t,c in edges)
    assert sum(arc[1]*c for i,t,c,arc in arcs)==lower
    return dict(U=lower,plan=[[i,t,arc[1]]for i,t,c,arc in arcs if arc[1]],
                alpha=left,beta={str(t):v for t,v in right.items()})


def audit():
    L,R=read_panel(ROOT/'evidence/panel.csv')
    acts={cut:{i:gates(L[i],base)for i in L}for cut,base in [(700,585),(816,711)]}
    assert all(not v[i]for v in acts.values()for i in L if L[i]['free']=='1')
    original=[{i for i,t in v.items()if t==(0,False)} for v in acts.values()]
    assert list(map(len,original))==[4,5]
    all_results=[]
    joint=[]
    for variant in ('recorded','both'):
        x,y=clocks(L,R,set(),variant,862)
        domains=face(x,y,original,[700,816],18,13)
        days=Counter()
        for t in sorted(y.values()):days[t]+=13
        mask=[(i,t)for i,(l,r)in domains.items()for t in days if l<=t<=r]
        for h,cut in enumerate((700,816)):
            U,V=totals(x,y,original[h],cut,18,13)
            P=U+V
            act=acts[cut]
            states=sorted(set(t for t in act.values()if t is not None))
            @lru_cache(None)
            def oracle(k):
                costs=[(i,t,max(0,x[i]-max(t,cut)) if act[i] is not None and act[i]<=states[k] else 0)
                       for i,t in mask]
                return minimum(x,days,costs)
            assert states[0]==(0,False) and oracle(0)['U']==U
            assert 2*U<P and 2*oracle(len(states)-1)['U']>=P
            lo,hi=0,len(states)-1
            while hi-lo>1:
                mid=(lo+hi)//2
                if 2*oracle(mid)['U']>=P:hi=mid
                else:lo=mid
            r,op=states[hi]
            ids=[i for i,t in act.items()if t==states[hi]]
            before,at=oracle(lo),oracle(hi)
            assert 2*before['U']<P<2*at['U']
            name='open' if op else 'closed'
            print('PASS universal',variant,cut,decimal(r),name,ids,P,2*before['U']-P,2*at['U']-P)
            all_results.append(dict(case=variant,cut=cut,radius=decimal(r),open=op,pivots=ids,
                                    P=P,before=before,after=at))
        threshold=max((F(r['radius']),r['open'])for r in all_results if r['case']==variant)
        assert not threshold[1]
        test={cut:{i for i,p in marks.items()if p is not None and p<=threshold}
              for cut,marks in acts.items()}
        entry={'case':variant,'radius':decimal(threshold[0])}
        for name,windows in [('early',[700]),('late',[816]),('sum',[700,816])]:
            costs=[(i,t,sum(max(0,x[i]-max(t,d)) for d in windows if i in test[d])) for i,t in mask]
            entry[name]=minimum(x,days,costs)
        joint.append(entry)
        u,v,w=(entry[key]['U']for key in ['early','late','sum'])
        assert w>u+v
        print('PASS distinct minima',variant,u,v,w,'gap',w-u-v)
    return all_results,joint

if __name__=='__main__':
    data,joint=audit()
    if len(sys.argv)==2 and sys.argv[1]=='--write':
        for fname,records in [('universal',data),('joint',joint)]:
            (ROOT/'certificates'/(fname+'.json')).write_text(json.dumps(records,separators=(',',':'),sort_keys=True)+'\n')
    else:
        # Equivalent optimal certificates should be accepted across Python versions.
        given=json.loads((ROOT/'certificates/universal.json').read_text())
        known=json.loads((ROOT/'certificates/joint.json').read_bytes())
        assert len(known)==len(joint)==2
        for x,y in zip(known,joint):
            assert (x['case'],x['radius'])==(y['case'],y['radius'])
            assert all(x[z]['U']==y[z]['U']for z in ['early','late','sum'])
        assert len(given)==len(data)
        for x,y in zip(given,data):
            assert all(x[k]==y[k]for k in x.keys()-{'before','after'})
            for side in ('before','after'):assert x[side]['U']==y[side]['U']

