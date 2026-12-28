"""Adversarial changes of complete labels, distinct from imputed scores."""
from decimal import Decimal as D
from fractions import Fraction as Q
import json,sys,argparse
from pathlib import Path
from study import ROOT,CAP,CUTS,BASE,A,B,clocks,read_panel,label,save
from layers import profile,face,allocate,evaluate,check_flow,monotone_test


def radius(r,h):
    # Infimal common sup-norm tolerance to permit a return. A tie may need epsilon more.
    a,b,c,d,e=[D(r['w'+str(BASE[h]+21*j)])for j in range(5)]
    m=min(b,c); t=min(d,e)
    return max(D(0),m-a,a-t,m-t)/2


def measure(out,left,right):
    marks=[{i for i,r in left.items() if label(r,h)}for h in [0,1]]
    qualify=[{i for i,r in left.items()if label(r,h)==False}for h in [0,1]]
    common=sorted(i for i in qualify[0]&qualify[1] if int(left[i]['day'])>=CAP)
    assert len(common)>=6
    tables=[];witness={};profiles=[]
    for i in common:
        profiles.append(dict(id=i,at700=radius(left[i],0),at816=radius(left[i],1)))
    save(out,'error-eligible.csv',profiles)
    for policy in ('recorded','both'):
        x,y=clocks(left,right,set(),policy,CAP)
        for k in range(7):
            chosen=set(common[:k])
            mm=[flags|chosen for flags in marks]
            iv=face(x,y,mm,CUTS,A,B)
            flow,fail=allocate(y,B,iv,A)
            assert bool(flow)==monotone_test(y,B,iv,A)
            if flow:check_flow(flow,x,y,A,B)
            key=policy+str(k)
            witness[key]=dict(changed=sorted(chosen),assignment=flow,hall=fail)
            for h,c in enumerate(CUTS):
                U,V,Z,p=profile(x,y,mm[h],c,A,B)
                assert U==A*sum(max(x[i]-c,0) for i in mm[h])
                if flow:assert evaluate(x,y,mm[h],c,flow)==(U,V)
                tables.append(dict(clock=policy,budget=k,start=c,eligible=len(common),U=U,V=V,
                                   F=U-V,share=p,percentage=f'{100*float(p):.5f}',same=int(bool(flow))))
    save(out,'error-count.csv',tables)
    (out/'error-proofs.json').write_text(json.dumps(witness,sort_keys=True,separators=(',',':'))+'\n')
    print('Equal-cap complete rows eligible for both windows',len(common))
    print([(r['clock'],r['budget'],r['start'],r['F'],r['percentage'],r['same'])for r in tables if r['budget']<=5])


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',type=Path,default=ROOT/'results')
    opts=ap.parse_args()
    opts.out.mkdir(exist_ok=True,parents=True)
    measure(opts.out,*read_panel(ROOT/'evidence/panel.csv'))
