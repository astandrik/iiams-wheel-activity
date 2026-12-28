"""Iiams male panel, exact matching checks. Requires only Python 3.11+."""
from pathlib import Path
import argparse, csv, json
from decimal import Decimal as D
from fractions import Fraction as Q
from itertools import combinations
from functools import cache
from layers import profile, face, allocate, evaluate, order_plan, check_flow, monotone_test

ROOT=Path(__file__).resolve().parents[1]
A,B=18,13
CAP=862
CUTS=(700,816)
BASE=(585,711)


def save(out, name, table):
    with (out/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator='\n')
        w.writeheader();w.writerows(table)


def label(row,h,strict=False,slack=D(0)):
    v=[row['w'+str(BASE[h]+21*j)] for j in range(5)]
    if not all(v):return None
    x,z,u,a,b=map(D,v)
    dip=max(z,u) if strict else min(z,u)
    return dip<x-slack and x+slack<=min(a,b)


def read_panel(file):
    with file.open(newline='') as f:rows=list(csv.DictReader(f))
    assert len(rows)==len(set(r['id'] for r in rows))==186
    left={r['id']:r for r in rows if r['arm']=='tr8'}
    right={r['id']:r for r in rows if r['arm']=='adlib'}
    assert (len(left),len(right))==(78,108)
    for i,r in left.items():
        if int(r['free']):assert not any(r[k] for k in r if k.startswith('w'))
        else:
            for h in (0,1):
                if int(r['day'])>CUTS[h]:assert label(r,h)!=None
    return left,right


def actual(row):
    return min(int(row['day'] or 1),CAP)


def clocks(left,right,chosen,policy,delta,shift=0):
    """Gaps are denominator positions with no known end, not named mice."""
    assert policy in ('treated','both','named','recorded')
    x={};y={}
    for i,r in left.items():
        if not r['day']:
            t=CAP if i in chosen and policy!='named' else 1
        elif not int(r['free']) or policy=='recorded':
            t=actual(r)
        elif i in chosen:t=min(int(r['day'])+delta,CAP)
        else:t=min(int(r['day'])+shift,CAP)
        x[i]=t
    for j,r in right.items():
        if not r['day']:v=CAP
        elif not int(r['free']) or policy=='recorded':v=actual(r)
        elif policy=='both':v=min(CAP,int(r['day'])+delta)
        else:v=CAP
        y[j]=v
    return x,y


def panel(out,left,right):
    book=[];proofs={}
    for p,r in [('recorded',0),('both',CAP)]:
        for rule in ('soft','strict'):
            for latent in (False,True):
                chosen={i for i,v in left.items() if int(v['free']) and latent}
                x,y=clocks(left,right,chosen,p,r)
                flags=[{i for i,v in left.items() if label(v,h,rule=='strict') or
                        (i in chosen and x[i]>CUTS[h])}for h in (0,1)]
                assert sum(v<=CUTS[0] for v in y.values())*B>=max(map(len,flags))*A
                iv=face(x,y,flags,CUTS,A,B)
                flow,fail=allocate(y,B,iv,A)
                assert bool(flow)==monotone_test(y,B,iv,A)
                key='-'.join((p,rule,'possible' if latent else 'documented'))
                proofs[key]=dict(intervals=iv,common=flow,obstruction=fail)
                for h,c in enumerate(CUTS):
                    mark=flags[h]
                    U,V,Z,f=profile(x,y,mark,c,A,B)
                    xt,yt=clocks(left,right,set(),p,r)
                    L=profile(xt,yt,set(),c,A,B)[2]
                    assert L>0 and U==A*sum(max(x[i]-c,0)for i in mark)
                    solo=order_plan(x,y,mark,A,B)
                    assert evaluate(x,y,mark,c,solo)==(U,V)
                    if flow:assert evaluate(x,y,mark,c,flow)==(U,V)
                    doc=[i for i,row in left.items() if label(row,h,rule=='strict')]
                    book.append(dict(case=key,start=c,end=CAP,complete=sum(label(v,h)!=None for v in left.values()),
                                 returns=len(doc),ids=' '.join(sorted(doc)),Zlower=L,Zat=Z,
                                 U=U,V=V,loss=U+V-Z,envelope=str(Q(U,L)),sharp=str(f),
                                 pct=f'{100*float(f):.6f}',same_max=int(not fail)))
    save(out,'cases.csv',book)
    (out/'faces.json').write_text(json.dumps(proofs,sort_keys=True,indent=1)+'\n')
    print('Cases: documented and possible')
    for r in book:print(r['case'],r['start'],r['U'],r['V'],r['pct'],r['same_max'])
    return book


def frontier(out,left,right):
    candidates=sorted(i for i,r in left.items()if int(r['free']))
    doc=[{i for i,v in left.items()if label(v,h)}for h in (0,1)]
    assert len(candidates)==5 and not doc[0]&doc[1]
    @cache
    def value(which,shift,delta,sub,h):
        x,y=clocks(left,right,sub,which,delta,shift)
        c=CUTS[h]
        marked=doc[h]|{i for i in sub if x[i]>c}
        U,V,Z,f=profile(x,y,marked,c,A,B)
        assert U==A*sum(max(x[i]-c,0)for i in marked)
        return U-V
    @cache
    def best(which,shift,delta,k,h):
        allowed=[i for i in candidates if which!='named'or not i.startswith('gap_')]
        return max((value(which,shift,delta,sub,h),sub)
                   for m in range(min(k,len(allowed))+1) for sub in combinations(allowed,m))
    table=[]
    witnesses={}
    for policy in ('treated','both','named'):
        for shift in (0,1):
            for k in range(6):
                for strict in (0,1):
                    d=dict(policy=policy,shift=shift,budget=k,strict=strict)
                    for h,c in enumerate(CUTS):
                        lo=shift-1;hi=863
                        while lo+1<hi:
                            mid=(lo+hi)//2
                            if best(policy,shift,mid,k,h)[0]>=strict:hi=mid
                            else:lo=mid
                        yes=hi<=CAP
                        d['first'+str(c)]=hi if yes else ''
                        d['prev'+str(c)]=best(policy,shift,lo,k,h)[0]if lo>=shift else ''
                        d['at'+str(c)]=best(policy,shift,hi,k,h)[0] if yes else ''
                        if yes:assert d['at'+str(c)]>=strict and (lo<shift or d['prev'+str(c)]<strict)
                    d.update(common='',id_count='',maxima_together='',U1='',V1='',U2='',V2='')
                    if d['first700'] and d['first816']:
                        delta=max(d['first700'],d['first816'])
                        target=best(policy,shift,delta,k,1)[1]
                        x,y=clocks(left,right,target,policy,delta,shift)
                        flags=[doc[h]|{i for i in target if x[i]>c} for h,c in enumerate(CUTS)]
                        iv=face(x,y,flags,CUTS,A,B)
                        plan,fail=allocate(y,B,iv,A)
                        assert bool(plan)==monotone_test(y,B,iv,A)
                        def passboth(edges):
                            return all(u-v>=strict for u,v in
                                (evaluate(x,y,flags[h],c,edges) for h,c in enumerate(CUTS)))
                        joint=bool(plan) and passboth(plan)
                        # Always test the simple assignment constructed from the later window.
                        if not joint:
                            plan=order_plan(x,y,flags[1],A,B)
                        if not passboth(plan):
                            # All returning records first (one order on both windows).
                            plan=order_plan(x,y,flags[0]|flags[1],A,B)
                        if not passboth(plan):
                            raise AssertionError('These assignments do not certify joint feasibility')
                        assert passboth(plan)
                        check_flow(plan,left,right,A,B)
                        used={i for i,j,mass in plan if i in target and mass and x[i]>max(CUTS[0],y[j])}
                        assert len(used)<=k
                        key=f'{policy}-{shift}-{k}-{strict}'
                        witnesses[key]=dict(x=x,y=y,marks=[sorted(m)for m in flags],extra=target,
                                            edges=plan,separate_face_empty=fail)
                        d.update(common=delta,id_count=len(used),maxima_together=int(joint))
                        for h,c in enumerate(CUTS):
                            u,v=evaluate(x,y,flags[h],c,plan)
                            d['U'+str(h+1)]=u;d['V'+str(h+1)]=v
                    table.append(d)
    save(out,'thresholds.csv',table)
    (out/'common.json').write_text(json.dumps(witnesses,sort_keys=True,separators=(',',':'))+'\n')
    print('Thresholds',len(table),'common certificates',len(witnesses))
    for d in table:
        if not d['strict'] and d['shift']==0 and d['budget']>=3:
            print(d['policy'],d['budget'],d['first700'],d['first816'],d['common'],d['maxima_together'])


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--panel',type=Path,default=ROOT/'evidence/panel.csv')
    ap.add_argument('--out',type=Path,default=ROOT/'results')
    args=ap.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    left,right=read_panel(args.panel)
    panel(args.out,left,right)
    frontier(args.out,left,right)

if __name__=='__main__':main()
