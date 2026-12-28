"""Compile the four modules from source and replay the result from an empty kernel."""
from pathlib import Path
import hashlib,os,re,subprocess,sys,tempfile,shutil
root=Path(__file__).resolve().parents[1]

def main(sdk):
    bin=sdk/'bin'
    with tempfile.TemporaryDirectory() as temp:
        d=Path(temp)
        env=dict(os.environ,PATH=str(bin)+os.pathsep+os.environ['PATH'],LEAN_NUM_THREADS='1',
                 LEAN_SYSROOT=str(sdk),LEAN_PATH=temp)
        def call(*args):
            res=subprocess.run(args,cwd=d,env=env,capture_output=True,text=True,timeout=270)
            log=res.stdout+res.stderr
            if log:print(log.strip(),flush=True)
            assert not res.returncode and not re.search(r'warning:|sorryAx|failed to replay|PANIC|error:',log)
            return log
        assert 'version 4.37.1,' in call(bin/'lean','--version')
        wanted=set()
        for name,dep in [('Window','Init'),('OrderWindow','Window'),('Band','Init'),('Contracts','OrderWindow Band')]:
            fname=name+'.lean'
            p=d/fname
            shutil.copyfile(root/'formal'/fname,p)
            text=p.read_text()
            assert re.findall(r'^import (.*)$',text,re.M)==dep.split()
            assert not re.search(r'\b(axiom|admit|unsafe|partial|native_decide|sorry|extern|sorryAx)\b',text)
            print(fname,hashlib.sha256(p.read_bytes()).hexdigest())
            s=call(bin/'lean','-j1','-o',name+'.olean',fname)
            if name!='Contracts':
                wanted|={name+'.'+v for v in re.findall(r'^theorem (\w+)',text,re.M)}
        assert len(re.findall(r'^example ',text,re.M))==23
        axioms={}
        for k,names in re.findall(r"'(\w+\.\w+)' depends on axioms: \[([^\]]*)\]",s):
            axioms[k]=set(names.replace(' ','').split(','))
        for k in re.findall(r"'(\w+\.\w+)' does not depend on any axioms",s):axioms[k]=set()
        assert set(axioms)==wanted and len(wanted)==34
        assert all(v<={'propext','Quot.sound','Classical.choice'}for v in axioms.values())
        assert 'replaying Contracts with --fresh' in call(bin/'leanchecker','--fresh','--verbose','Contracts')
        print('PASS 34 inventories, 23 explicit imported types, fresh replay')
        # Ensure the type contract catches a strengthened bound, not merely a missing import.
        for i,(old,new) in enumerate([('atEnd k r) < M','atEnd k r) < M-1'),
                ('s-m*S-k ∧ late','s-m*S+k ∧ late'),
                ('min b c - e < min','min b c - e ≤ min'),
                ('K-L ≤ R-L','K-L < R-L'),
                ('z=2*t','z=3*t'),
                ('-penalty*k','+penalty*k'),
                ('10*(k+e)-27)) ≤ 50','10*(k+e)-27)) ≤ 47'),
                ('(p+q)*n < p*(M-max 0','(p+q)*n ≤ p*(M-max 0')]):
            assert text.count(old)==1
            test=d/('Negative'+str(i)+'.lean')
            test.write_text(text.replace(old,new).split('#print')[0])
            res=subprocess.run([bin/'lean','-j1',test.name],cwd=d,env=env,capture_output=True,text=True,timeout=75)
            msg=res.stdout+res.stderr
            line=text[:text.index(old)].count('\n')+1
            assert res.returncode and msg.lower().count('error:')==1 and 'type mismatch' in msg.lower(),msg[:800]
            print('EXPECTED REJECTION',i,'mismatched contract around line',line)
if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:raise SystemExit('Supply path to the Lean 4.37.1 installation')
    main(Path(sys.argv[1]).resolve(strict=True))
