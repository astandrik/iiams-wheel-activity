"""Sensitivity to a common bound on adversarial perturbations of complete scores."""
from decimal import Decimal as D
import json,argparse
from pathlib import Path
from study import ROOT,BASE,CUTS,CAP,A,B,clocks,read_panel,label,save
from layers import profile,face,allocate,evaluate,order_plan
from fragility import radius


def choose(r,h,eps):
    if label(r,h) is None:return None
    vals=[D(r['w'+str(BASE[h]+21*j)])for j in range(5)]
    a,b,c,d,e=vals
    t=min(a,d,e)+eps
    if t<a-eps or min(b,c)-eps>=t:return None
    out=[t,b-eps,c-eps,d+eps,e+eps]
    assert max(abs(u-v)for u,v in zip(out,vals))<=eps
    assert min(out[1:3])<out[0]<=min(out[3:])
    return list(map(str,out))


def run(left,right,folder):
    knots=sorted({D(0)}|{radius(v,h)for h in (0,1) for v in left.values()if label(v,h)!=None})
    audit=[];answers={}
    for choice in ['recorded','both']:
        x,y=clocks(left,right,(),choice,CAP)
        for ix,r in enumerate(knots):
            done=False
            for loc,eps in [('at',r),('above',(r+knots[ix+1])/2 if ix+1<len(knots) else r+D('0.01'))]:
                score=[[ (i,choose(v,h,eps)) for i,v in left.items() ]for h in (0,1)]
                mods=[{i:v for i,v in values if v}for values in score]
                mm=[set(item)for item in mods]
                limits=[profile(x,y,mm[h],c,A,B)for h,c in enumerate(CUTS)]
                U,V=[(a,b)for a,b,_,_ in limits]
                row=dict(policy=choice,radius=r,side=loc,tested=eps,marked1=len(mm[0]),marked2=len(mm[1]),
                         U1=U[0],V1=U[1],U2=V[0],V2=V[1],F1=U[0]-U[1],F2=V[0]-V[1])
                audit.append(row)
                if min(row['F1'],row['F2'])<0:continue
                iv=face(x,y,mm,CUTS,A,B)
                flow,fail=allocate(y,B,iv,A)
                cand=[flow]+[order_plan(x,y,marked,A,B)for marked in [mm[0],mm[1],mm[0]|mm[1]]]
                for order,edges in enumerate(cand):
                    if not edges:continue
                    gains=[evaluate(x,y,mm[h],cut,edges)for h,cut in enumerate(CUTS)]
                    if all(u-v>0 for u,v in gains):break
                else:raise AssertionError((choice,row,'first simultaneous witness still needed'))
                answers[choice]=dict(r=r,side=loc,eps=eps,values=mods,marks=[sorted(j) for j in mm],
                                     edges=edges,gains=gains,face_fail=fail,method=order)
                print('threshold',row,'realized',gains,'method',order)
                done=True
                break
            if done:break
    assert set(answers)=={'recorded','both'}
    save(folder,'perturb.csv',audit)
    (folder/'perturb.json').write_text(json.dumps(answers,sort_keys=True,default=str,separators=(',',':'))+'\n')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',type=Path,default=ROOT/'results')
    opts=ap.parse_args()
    opts.out.mkdir(exist_ok=True,parents=True)
    run(*read_panel(ROOT/'evidence/panel.csv'),opts.out)
