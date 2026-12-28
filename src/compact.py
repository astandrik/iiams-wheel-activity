"""Produce a compact audit appendix and verify its witnesses without solving a flow.

Counts use the original arm denominators. The aggregate reconstruction
requires no named partner for the residual unmarked records.
"""
import argparse,csv,json
from collections import Counter,defaultdict
from decimal import Decimal as Q
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
CUT=(700,816)
START=(585,711)
TICK=Q('0.0000000005')

def read(p):
    with p.open(newline='')as f:return list(csv.DictReader(f))
def write(p,rows):
    with p.open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def tex(p,rows):
    p.write_text(''.join(' & '.join(map(str,row))+r' \\'+'\n' for row in rows))


def summarize(arm,rows):
    return {r['id']:r for r in rows if r['arm']==arm}
def at(v):
    return min(862,max(700,v))
def exact(v):
    return format(v,'f')
def block(r,i):
    nums=[r['w'+str(START[i]+21*j)]for j in range(5)]
    return list(map(Q,nums)) if all(nums) else None
def mark(w):
    return min(w[1:3])<w[0]<=min(w[3:])

def gate(w):
    # Bounds on the same personal reference in both tests.
    b,d=min(w[1:3]),min(w[3:])
    closed=w[0]-d
    opened=b-min(w[0],d)
    radius=max(closed,opened,Q(0))/2
    return radius,opened>=max(closed,Q(0))


def fill(a,b):
    # Monotone completion of all residual units. Fixed row order at ties.
    u=sorted([v for v,z in a.items()for _ in range(z)])
    v=sorted([d for d,w in b.items()for _ in range(w)])
    assert len(u)==len(v)
    return list(zip(u,v))

def run(basefolder):
    out=basefolder/'certificates'
    typeset=basefolder/'article/cert'
    out.mkdir(parents=True,exist_ok=True)
    typeset.mkdir(parents=True,exist_ok=True)
    panel=read(ROOT/'evidence/panel.csv')
    left=summarize('tr8',panel);right=summarize('adlib',panel)
    x={i:at(int(v['day'] or 1))for i,v in left.items()}
    yR={j:at(int(v['day']or 862)) for j,v in right.items()}
    yE={j:(862 if right[j]['free']=='1' else s)for j,s in yR.items()}
    assert sum(1 for j in yR if yR[j]!=yE[j])==5
    assert all(yR[j]==700 and yE[j]==862 for j in yR if yR[j]!=yE[j])
    base=[set(),set()]; marked=[];active=[]
    for i,r in sorted(left.items()):
        for h,cut in enumerate(CUT):
            w=block(r,h)
            if w is None:continue
            threshold,opened=gate(w)
            active.append(dict(e=threshold,open=int(opened),cut=cut,id=i,end=x[i],
                               **dict(zip(['score_'+j for j in 'abcde'],map(exact,w)))))
            if mark(w):
                base[h].add(i)
                marked.append(dict(cut=cut,id=i,end=x[i],days=max(0,x[i]-cut),
                                   strict=int(max(w[1:3])<w[0]),registry_line=r['row']))
    active.sort(key=lambda r:(r['e'],r['open'],r['cut'],r['id']))
    assert len(active)==120 and len(marked)==9
    assert not base[0]&base[1]
    write(out/'activation.csv',active)
    write(out/'returns.csv',marked)
    tex(typeset/'return-map.tex',[(h['cut'],h['id'],h['registry_line'],h['end'],h['days'],
                            'yes' if h['strict'] else 'no')for h in sorted(marked,key=lambda u:(u['cut'],u['id']))])
    # Effective dates for the documented upper witnesses. The endpoints
    # 700 and 862 pool records outside this range.
    endpoints=sorted(set(x.values())|set(yR.values()))
    times=[]
    for d in endpoints:
        times.append(dict(day=d,tr8=list(x.values()).count(d),AL=list(yR.values()).count(d),
                          AL_extended=list(yE.values()).count(d),
                          early=sum(x[i]==d for i in base[0]),late=sum(x[i]==d for i in base[1])))
    assert len(times)==57
    write(out/'endpoints.csv',times)
    tex(typeset/'time-map.tex',[[times[j][k]for j in range(i,len(times),19)
                              for k in ['day','tr8','AL','early','late']]for i in range(19)])
    high=[]
    for t in range(817,863):
        t0=sum(s>=t and i not in base[0]|base[1]for i,s in x.items())
        ctrl=sum(s>=t for s in yE.values())
        high.append(dict(day=t,tr8_neither=t0,AL_extended=ctrl,spare=18*t0-13*ctrl))
    assert min((r['spare'],r['day']) for r in high)==(56,819)
    assert sum(r['spare']for r in high)==5116
    write(out/'day-capacity.csv',high)

    marginal=[r for r in active if not mark(block(left[r['id']],CUT.index(r['cut'])))]
    assert len(marginal)==111
    assert marginal[12]['e']==Q('0.0259352105')
    tex(typeset/'activation-map.tex',[(i+1,r['id'],r['cut'],r['end'],f"{r['e']:.10f}",'open' if r['open'] else 'closed') for i,r in enumerate(marginal[:13])])
    witness=json.loads((ROOT/'independent/certificates-C.json').read_text())
    edited=[]; assignment=[]; certs=[]; compact={}; tex_edits=[]; remainders=[]
    for scen,clock,kind,policy,serial in [('narrow',yR,'free_joint_table','R free',11),
                                         ('broad',yE,'free_joint_table','E free',7),
                                         ('narrow',yR,'fixed_baseline_denominators','R fixed',12),
                                         ('broad',yE,'fixed_baseline_denominators','E fixed',9)]:
        q=witness[scen][kind]
        assert 1<=serial<=len(marginal)
        r=marginal[serial-1]
        eps=Q(q['infimum']);above=Q(q['example_radius'])
        assert r['e']==eps and r['open'] and above==eps+TICK
        marks=[set(s) for s in base]
        for rec in marginal[:serial]:
            marks[CUT.index(rec['cut'])].add(rec['id'])
        assert all(set(k)==marks[h] for h,k in enumerate([[i for i in base[h]]+
                    [j for c,j,s in q['edits'] if c==cut] for h,cut in enumerate(CUT)]))
        for c,i,values in q['edits']:
            orig=block(left[i],CUT.index(c)); final=list(map(Q,values))
            assert not mark(orig)and mark(final)
            assert max(abs(u-v) for u,v in zip(orig,final))<=above
            if i==r['id'] and c==r['cut']:
                # One common half-nanounit makes the strict after-value exact.
                diff=[z*2*10**9 for z in (f-o for o,f in zip(orig,final))]
                assert all(z==int(z)for z in diff)
                tex_edits.append([i,'before']+[int(z*2*10**9) for z in orig])
                tex_edits.append(['','after']+[int(z*2*10**9) for z in final])
            for j,(u,v)in enumerate(zip(orig,final),1):
                edited.append(dict(case=policy,cut=c,id=i,cell=j,epsilon=above,
                                   before=exact(u),after=exact(v),change=exact(v-u)))
        used=marks[0]|marks[1]
        occ=defaultdict(Counter)
        for i,j,mass in q['coupling']:
            if i in used:occ[i][clock[j]]+=mass
        partial=Counter(clock.values())
        partial=Counter({d:13*t for d,t in partial.items()})
        costs=[0,0]; profits=[0,0]; baseprofits=[0,0]
        compact[policy]={}
        for i in sorted(used):
            assert sum(occ[i].values())==18
            compact[policy][i]=dict(sorted(occ[i].items()))
            for day,mass in sorted(occ[i].items()):
                partial[day]-=mass
                assignment.append(dict(case=policy,id=i,tr8=x[i],control=day,units=mass))
                for h,c in enumerate(CUT):
                    g=mass*max(0,x[i]-max(day,c))
                    costs[h]+=g
                    if i in marks[h]:profits[h]+=g
                    if i in base[h]:baseprofits[h]+=g
        assert min(partial.values())>=0
        rem=Counter(x[i]for i in x if i not in used)
        residual=fill({s:18*z for s,z in rem.items()},partial)
        for h,c in enumerate(CUT):
            v=sum(max(0,u-max(t,c))for u,t in residual)
            remainders.append(dict(case=policy,cut=c,contribution_of_reserved_rows=costs[h],
                                   contribution_of_remaining_rows=v))
            costs[h]+=v
        for h,c in enumerate(CUT):
            record=q['adjusted'][h]
            assert (costs[h],profits[h])==(record['P'],record['U'])
            assert 2*profits[h]>costs[h]
            if kind.startswith('fixed'):
                goal=[(8424,35276),(3834,13002)]if scen=='narrow' else [(8424,24899),(3834,10012)]
                assert (baseprofits[h],costs[h])==goal[h]
            certs.append(dict(case=policy,cut=c,serial=serial,e=eps,pivot=r['id'],U=profits[h],V=costs[h]-profits[h],
                            total=costs[h],baseline_U=baseprofits[h],F=2*profits[h]-costs[h]))
    write(out/'changes.csv',edited)
    write(out/'reserved.csv',assignment)
    write(out/'residual.csv',remainders)
    write(out/'half.csv',certs)
    tex(typeset/'edits-map.tex',tex_edits)
    # Print only non-default partner masses. All other reserved rows use 18 at 700.
    offset=lambda day:day-700
    rows=[]
    for case,lines in compact.items():
        first=True
        for i,v in lines.items():
            if v=={700:18}: continue
            text=' '.join(f'{offset(d)}({s})' for d,s in v.items())
            rows.append((case if first else '',i,text))
            first=False
    assert len(rows)==44 and rows[16][0]=='R fixed'
    tex(typeset/'reserve-free.tex',rows[:16])
    tex(typeset/'reserve-fixed.tex',rows[16:])
    print('PASS 57 end-date bins, 120 complete histories, 13 entry radii, tail minimum 56')
    print('PASS four reduced plans with monotone residual completion and strict changes;',len(rows),'non-default rows')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',type=Path,default=ROOT)
    run(ap.parse_args().out)
