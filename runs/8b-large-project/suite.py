"""The project's own tests of the pinned commit, run on the code of a session. Prints the tests that fail. suite.py full : on all right patches together"""
import json,os,re,shutil,subprocess,sys,tempfile
def suite(files):
    d=tempfile.mkdtemp(prefix='s-'); [shutil.copytree('/p/'+x,d+'/'+x) for x in('tests','sqlglotc')]
    for f,c in files.items():
        if f.startswith('sqlglot/') or '/' not in f: os.makedirs(os.path.dirname(f'{d}/{f}') or d,exist_ok=True); open(f'{d}/{f}','w').write(c)
    try: p=subprocess.run([sys.executable,'-m','unittest'],cwd=d,capture_output=True,text=True,timeout=900,env={**os.environ,'PYTHONDONTWRITEBYTECODE':''})
    except subprocess.TimeoutExpired: return ['TIMEOUT'],0
    shutil.rmtree(d,ignore_errors=True)
    ran=re.search(r'Ran (\d+) tests',p.stderr); return sorted({m[0] for m in re.findall(r'^(?:FAIL|ERROR): (\S+ \([\w.]+\))()',p.stderr,re.M)}),int(ran[1]) if ran else 0
if __name__=='__main__':
    from selfcheck import build,DO,APP
    print('untouched',suite(APP)); print('all patches',suite(build(DO)))
