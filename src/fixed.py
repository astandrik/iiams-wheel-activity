"""Check fixed-denominator bounds by exchange, without using the flow solver."""
import hashlib,json
from pathlib import Path
from fractions import Fraction as Q
from decimal import Decimal
from study import ROOT,read_panel,clocks,label
from validate import actual,indicators,FIELDS
from perturb import choose
from layers import profile

def greedy_no_loss(x,y,mark,cut):
    # To keep P=Z, a control can use a row only if its day is at most the
    # effective row day. Send the largest remaining controls to eligible
    # unmarked rows first. Within the same label any choice is optimal.
    remaining={i:18 for i in x}
    U=0
    for j in sorted(y,key=y.get,reverse=True):
        value=max(cut,y[j])
        need=13
        for i in sorted(x,key=lambda k:(k in mark,k)):
            if max(cut,x[i])<value:continue
            w=min(need,remaining[i])
            if i in mark:U+=w*(x[i]-value)
            need-=w;remaining[i]-=w
            if not need:break
        assert not need
    assert not sum(remaining.values())
    return U

def audit():
    study=ROOT/'evidence'/'panel.csv'
    L,R=read_panel(study)
    data=json.loads((ROOT/'independent'/'certificates-C.json').read_text())
    assert hashlib.sha256(study.read_bytes()).hexdigest()==data['panel_sha256']
    base=[{i for i,r in L.items()if label(r,h)}for h in range(2)]
    for policy,scenario in [('recorded','narrow'),('both','broad')]:
        x,y=clocks(L,R,set(),policy,862)
        assert data[scenario]['adlib_dates']==y and data['tr8_dates']==x
        target=[sum(profile(x,y,base[h],c,18,13)[:2]) for h,c in enumerate((700,816))]
        for rule in ('fixed_baseline_denominators','free_joint_table'):
            f=data[scenario][rule]
            eps=Decimal(f['infimum'])
            e=Decimal(f['example_radius'])
            at=[{i for i,r in L.items()if choose(r,h,eps)}for h in range(2)]
            new=[{i for i,r in L.items()if choose(r,h,e)}for h in range(2)]
            assert [sorted(ids)for ids in at]==[sorted(d)for d in f['masks_at_infimum']]
            assert e>eps and not f['attained']
            # Every extra flag is possible for every strictly larger radius.
            for h in range(2):
                for i in new[h]-at[h]:
                    a,b,c,d,g=[Decimal(L[i][v])for v in FIELDS[h]]
                    assert min(b,c)-min(a,d,g)==2*eps and a-min(d,g)<=2*eps
            edits=[set(),set()]
            for cut,i,vals in f['edits']:
                h=(700,816).index(cut)
                assert i in new[h]-base[h] and indicators(vals)
                assert max(abs(Q(s)-Q(L[i][v]))for s,v in zip(vals,FIELDS[h],strict=True))<=Q(e)
                edits[h].add(i)
            assert all(edits[h]|base[h]==new[h]for h in range(2))
            uv0=actual(f['coupling'],x,y,base)
            uv=actual(f['coupling'],x,y,new)
            assert all(u>v for u,v in uv)
            assert all(sum(d)==sum(a)for d,a in zip(uv0,uv))
            if rule.startswith('fixed'):
                assert list(map(sum,uv))==target
                assert all(tuple(uv0[h])==profile(x,y,base[h],c,18,13)[:2] for h,c in enumerate([700,816]))
                if policy=='recorded':
                    assert target[0]==18*sum(max(700,u)for u in x.values())-13*sum(max(700,v)for v in y.values())
                    result=2*greedy_no_loss(x,y,at[0],700)-target[0]
                    assert result==-730
                else:
                    result=target[0]-2*profile(x,y,at[0],700,18,13)[1]
                    assert result==-567
            else:
                result=min(profile(x,y,at[h],c,18,13)[0]-profile(x,y,at[h],c,18,13)[1]
                           for h,c in enumerate((700,816)))
            assert result<0
            print('PASS',scenario,rule,eps,'ceiling',result,'witness',uv)
    x,a=clocks(L,R,set(),'recorded',0)
    _,b=clocks(L,R,set(),'both',862)
    assert all(a[j]<=700 and b[j]==862 for j in a if a[j]!=b[j])
    vals=[18*sum(t==862 and i not in base[0] for i,t in x.items())-13*sum(t==862 for t in r.values()) for r in (b,a)]
    assert vals==[236,301]
    forced=13*162*sum(a[j]!=b[j]for j in a)
    required=profile(x,a,base[0],700,18,13)[1]-profile(x,b,base[0],700,18,13)[1]
    assert forced-required==153
    print('PASS across-scenario discrepancy',forced,required)
if __name__=='__main__':audit()
