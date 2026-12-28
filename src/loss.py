"""Exact set of reverse-loss masses at the two-window maximum. No optimizers."""
from study import ROOT,read_panel,clocks,CUTS,label,save
from validate import actual
from pathlib import Path
from collections import Counter
import argparse,json

def run(out):
    L,R=read_panel(ROOT/'evidence/panel.csv')
    x,y=clocks(L,R,set(),'both',862)
    marks=[{i for i,r in L.items() if label(r,h)}for h in [0,1]]
    # At any layer, the negative-gain group's mass in excess of
    # long controls is a lower bound on V_t, truncated at zero.
    deficits={}
    for t in range(701,863):
        n=18*sum(i not in marks[0] and u>=t for i,u in x.items())
        high=13*sum(v>=t for v in y.values())
        deficits[t]=high-n
    assert sum(max(0,-v)for v in deficits.values())==16475
    assert deficits[862]==-236
    spare={t:s for t,s in deficits.items()if s>0}
    assert spare==dict.fromkeys(range(701,704),31)|dict.fromkeys(range(704,707),18)|dict.fromkeys(range(732,735),2)
    assert all(not r['day']or int(r['day'])<862 for r in R.values() if r['free']=='1')
    # A decrease of any flexible control date from the cap would strictly
    # increase the last layer's bound. With controls fixed, each added
    # treated day requires 18 units of unused high-control mass.
    max_days=sum(max(v,0)//18 for v in deficits.values())
    assert max_days==6
    assert set(i for i in L if int(L[i]['free'])).isdisjoint(marks[0])
    edges=json.loads((ROOT/'results/faces.json').read_text())['both-soft-documented']['common']
    pairs=[(j,mass)for i,j,mass in edges if i=='m485']
    assert set(pairs)=={('m333',13),('m379',5)}
    assert all(y[j]==706 for j,_ in pairs)
    losses=[]
    for k in range(max_days+1):
        row=x.copy()
        if k:row['m485']=700+k
        uv=actual(edges,row,y,marks)
        assert uv==[[8424,16475],[3834,6178]]
        Z=18*sum(max(0,v-700)for v in row.values())-13*sum(max(0,v-700) for v in y.values())
        loss=sum(m*max(0,y[j]-max(row[i],700)) for i,j,m in edges)
        assert loss==153-18*k and Z+loss==24899
        losses.append(dict(extra_effective_days=k,m485=row['m485'],U=uv[0][0],V=uv[0][1],Z=Z,L=loss))
    x['m485']=707
    assert actual(edges,x,y,marks)[0][1]>16475
    assert deficits[707]<18
    print('PASS exact integer loss set, from 153 to 45 in steps of 18, day 707 rejected')
    save(out,'loss-set.csv',losses)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',type=Path,default=ROOT/'results')
    run(ap.parse_args().out)
