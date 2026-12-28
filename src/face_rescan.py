"""Closing test: enumerate residual effective dates without changing the source or the article."""
from study import ROOT,read_panel,label,clocks,profile
from validate import actual
from itertools import product
import json
from collections import Counter

def run():
    L,R=read_panel(ROOT/'evidence/panel.csv')
    x,y=clocks(L,R,set(),'both',862)
    M=[{i for i in L if label(L[i],h)}for h in (0,1)]
    edges=json.loads((ROOT/'results/faces.json').read_bytes())['both-soft-documented']['common']
    rows=[i for i,r in L.items()if r['free']=='1']
    assert len(rows)==5 and all(i not in M[0]|M[1]for i in rows)
    # Any loss of control capacity at the last layer would raise the minimum V.
    assert 18*sum(v==862 and i not in M[0]for i,v in x.items())-13*sum(v==862 for v in y.values())==236
    base=profile(x,y,M[0],700,18,13)
    assert base[:3]==(8424,16475,24746)
    possible=[]
    for i in rows:
        allowed=[]
        for u in range(max(700,x[i]),863):
            U,V,_,_=profile(x|{i:u},y,M[0],700,18,13)
            assert U==8424 and V>=16475
            if V==16475:allowed.append(u)
        possible.append(allowed)
    assert sorted(map(len,possible))==[1,7,7,7,7]
    kept=Counter()
    for j,select in enumerate(product(*possible),1):
        z=x|dict(zip(rows,select))
        u,v,net,_=profile(z,y,M[0],700,18,13)
        if (u,v)!=(8424,16475):continue
        # Transfer the saved pairing to the single slot using any of the six days.
        changed=[i for i in rows if z[i]>max(700,x[i])]
        assert len(changed)<=1
        perm={}
        if changed:perm={'m485':changed[0],changed[0]:'m485'}
        trial=[(perm.get(i,i),k,b)for i,k,b in edges]
        assert actual(trial,z,y,M)==[[8424,16475],[3834,6178]]
        kept[u+v-net]+=1
    assert j==2401 and kept=={153:1,135:4,117:4,99:4,81:4,63:4,45:4}
    print('PASS 2401 effective date vectors, 25 compatible common assignments, seven losses')
if __name__=='__main__':run()
