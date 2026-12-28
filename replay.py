"""Reproduce the published analysis. All work occurs in a disposable local directory."""
from pathlib import Path
import argparse, tempfile, hashlib, os, sys, subprocess, shutil
ROOT=Path(__file__).resolve().parent

def hashed(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def manifest():
    file=ROOT/'SHA256SUMS'
    wanted={}
    for line in file.read_text().splitlines():
        h,key=line.split('  ',1)
        p=ROOT/key
        assert not p.is_symlink() and p.resolve().is_relative_to(ROOT) and p.is_file()
        assert key not in wanted and hashed(p)==h,key
        wanted[key]=h
    assert set(wanted)=={str(p.relative_to(ROOT)) for p in ROOT.rglob('*')if p.is_file()
        and p!=file and not p.name.startswith('.') and '.git' not in p.relative_to(ROOT).parts and '__pycache__'not in p.parts}
    print('PASS manifest',len(wanted),'files',flush=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw',type=Path,help='optional local folder with 4 named Figshare files and nature.pdf')
    ap.add_argument('--pdf-python',type=Path,help='Python with pypdf for --raw')
    ap.add_argument('--rscript',type=Path,help='an Rscript executable for base-R validation')
    ap.add_argument('--lean-sdk',type=Path,help='Lean 4.37.1 folder containing bin/lean and bin/leanchecker')
    ap.add_argument('--fig-python',type=Path,help='Python with matplotlib and numpy for figure rebuild')
    ap.add_argument('--paper',action='store_true',help='run cached Tectonic and byte-compare the article')
    ap.add_argument('--manifest',action='store_true',help='also verify all files listed in SHA256SUMS')
    a=ap.parse_args()
    if not __debug__ or sys.version_info<(3,11):
        raise SystemExit('Use Python >=3.11 with assertions enabled.')
    if a.manifest:manifest()
    env=dict(os.environ,PYTHONNOUSERSITE='1',PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',
             OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',SOURCE_DATE_EPOCH='1798434000',MPLBACKEND='Agg')
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)
        def run(name,*cmd,where=tmp,limit=180):
            print('==',name,flush=True)
            subprocess.run(cmd,check=True,env=env,cwd=where,timeout=limit)
        def step(script,*extra):
            run(script,sys.executable,'-E','-B',ROOT/'src'/script,*extra)
        raw=a.raw.resolve() if a.raw else None
        if raw:
            folder=tmp/'evidence'
            run('raw input replay',a.pdf_python.absolute()if a.pdf_python else sys.executable,
                '-I','-B',ROOT/'src/extract.py',raw,folder)
            for key in ['panel.csv','partial.csv','vertices.csv','curve-check.csv','link-ledger.csv']:
                assert (ROOT/'evidence'/key).read_bytes()==(folder/key).read_bytes(),key
            print('PASS five files match the original-input extraction')
        run('curve calibration',sys.executable,'-B',ROOT/'src/calibration.py')
        for f in ('families.py','geometry_tests.py','extensions.py','referee5.py','referee7.py','size_band.py','from_print.py'):
            step(f)
        d=tmp/'results'
        for f in ('study.py','fragility.py','perturb.py','loss.py'):
            step(f,'--out',d)
        step('validate.py',d)
        expected=sorted((ROOT/'results').glob('*'))
        assert len(expected)==len(list(d.iterdir()))==10
        for p in expected:
            assert p.read_bytes()==(d/p.name).read_bytes(),p.name
        print('PASS ten analysis outputs byte-identical')
        run('independent implementation',sys.executable,'-I','-B',ROOT/'independent/verify_C.py',limit=240)
        step('fixed.py')
        step('face_rescan.py')
        step('identities.py',tmp/'identity.csv')
        step('frozen.py')
        step('universal.py')
        step('check_universal.py',tmp/'universal.csv')
        step('compact.py','--out',tmp/'compact')
        mirrored=list((tmp/'compact'/'certificates').glob('*.csv'))+list((tmp/'compact'/'article'/'cert').glob('*.tex'))
        expected_compact={f.relative_to(ROOT) for f in (ROOT/'certificates').glob('*.csv') if f.name!='size-map.csv'}
        expected_compact.update(f.relative_to(ROOT) for f in (ROOT/'article'/'cert').glob('*.tex'))
        assert len(expected_compact)==14
        assert {f.relative_to(tmp/'compact') for f in mirrored}==expected_compact
        for f in mirrored:assert f.read_bytes()==(ROOT/f.relative_to(tmp/'compact')).read_bytes(),f
        print('PASS all fourteen compact certificate files byte-identical')
        if a.rscript:
            run('base R',a.rscript.absolute(),'--vanilla',ROOT/'src/crosscheck.R',raw or '-',ROOT,tmp/'universal.csv',tmp/'identity.csv')
        if a.lean_sdk:
            run('Lean formal fragment',sys.executable,'-I','-B',ROOT/'src/lean_check.py',a.lean_sdk.resolve(),limit=620)
        if a.fig_python or a.paper:
            art=tmp/'article'
            shutil.copytree(ROOT/'article',art,ignore=shutil.ignore_patterns('*.log','*.out','*.aux','paper.pdf'))
            if a.fig_python:
                figs=tmp/'figures'
                env.setdefault('MPLCONFIGDIR',str(tmp/'mpl'))
                run('figures',a.fig_python.absolute(),'-B',ROOT/'article/figs/draw.py',figs)
                expected=[f for f in (art/'figs').iterdir()if f.suffix in ('.pdf','.svg')]
                assert len(expected)==len(list(figs.iterdir()))==12
                for f in expected:
                    assert f.read_bytes()==(figs/f.name).read_bytes(),f.name
                    shutil.copyfile(figs/f.name,f)
                print('PASS six PDF and six SVG figures byte-identical')
            if a.paper:
                run('typeset','tectonic','--only-cached','--untrusted','--keep-logs','paper.tex',where=art)
                log=(art/'paper.log').read_text(errors='replace')
                for needle in ['Overfull','Missing character:','undefined references','LaTeX Warning: Citation','LaTeX Warning: Reference']:
                    assert needle not in log,needle
                print('Rebuilt SHA256',hashed(art/'paper.pdf'))
                assert hashed(art/'paper.pdf')==(ROOT/'paper.sha256').read_text().strip().split()[0]
                print('PASS byte-identical manuscript')
    print('PASS all requested checks',flush=True)
if __name__=='__main__':main()
