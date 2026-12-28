"""Offline rational calibration of the published curve projections."""
from extract import ROOT,ARMS,rows,infer,Q
def main():
    data=ROOT/'evidence'
    panel=rows(data/'panel.csv')
    verts=rows(data/'vertices.csv')
    cal=rows(data/'curve-check.csv')
    assert len(cal)==8
    for z in cal:
        entries=[v for v in panel if v['arm']==z['arm'] and v['day']]
        curve=[u for u in verts if u['arm']==z['arm']and u['object']==z['object']]
        omitted,slope,offset=infer(curve,[int(v['day'])for v in entries],ARMS[z['arm']][1],Q(z['eps']))
        marks={u['id'] for u in entries if int(u['day'])in omitted}
        assert set(z['omitted'].split())==marks=={u['id']for u in entries if u['free']=='1'}
        assert (slope,offset)==(z['slope'],z['offset'])
    ledger=rows(data/'link-ledger.csv')
    from collections import Counter
    assert Counter(r['status']for r in ledger)==dict(observed=1408,partial=22,blank=5,absent=375,unlinked=50)
    linked=[r['line']for r in ledger if r['line']]
    assert len(linked)==len(set(linked))==1435
    grid={(r['id'],r['start']):r for r in ledger}
    assert len(grid)==1860
    for r in panel:
        for k,value in r.items():
            if k.startswith('w'):
                link=grid[r['id'],k[1:]]
                assert bool(value)==(link['status']=='observed')
    print('PASS 1,860 positions and 1,435 source-addressed cells')
    print('PASS two traces per arm, two tolerances, eight affine fits')
if __name__=='__main__':main()
