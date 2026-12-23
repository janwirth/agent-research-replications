"""Gets the open-source project at one fixed commit, and gives the part of it that a session sees.
python3 project.py FOLDER   clones it (needs network, once). Later the folder is read from SQLGLOT_DIR."""
import os,subprocess,sys
URL,COMMIT='https://github.com/tobymao/sqlglot','e43ff350b195336b1890ed1785d97d165f8889cd'
TOP=['README.md','AGENTS.md','CLAUDE.md','CONTRIBUTING.md','LICENSE','Makefile','MANIFEST.in','pyproject.toml','setup.cfg','setup.py']
def get(d):
    os.makedirs(d); g=lambda *a:subprocess.run(['git','-C',d,*a],check=True)
    g('init','-q'); g('fetch','-q','--depth','1',URL,COMMIT); g('checkout','-q',COMMIT)
def files():
    d=os.environ['SQLGLOT_DIR']; r={}
    for f in TOP: r[f]=open(f'{d}/{f}').read()
    for top in('sqlglot','sqlglotc','tests'):
        for p,ds,fs in os.walk(f'{d}/{top}'):
            ds[:]=[x for x in ds if x!='__pycache__']
            for f in fs:
                if not f.endswith(('.gz','.pyc')): r[os.path.relpath(f'{p}/{f}',d)]=open(f'{p}/{f}').read()
    r['sqlglot/_version.py']='__version__ = "30.99.0"\n__version_tuple__ = (30, 99, 0)\n'
    return r
if __name__=='__main__': get(sys.argv[1])
