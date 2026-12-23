"""Runs the sessions: SQLGLOT_DIR=clone RIG_IMAGE=agent-rig-sqlglot:1 python3 trial.py OUT probe|trial
Each session is shrunk after it is saved: the first folder is dropped, and each turn keeps only the files that differ from the turn before."""
import glob,json,os,sys,threading
sys.dont_write_bytecode=True; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import rig
from make import session,APP
H,N,O='claude-haiku-5-5','claude-sonnet-5-6','claude-opus-5-6'
SETS=dict(probe=[session('dump50',9,N)],trial=[session('dump50',s,m) for s in(1,2) for m in(H,N,O)]+[session('turns50',1,m) for m in(H,N,O)])
def shrink(p):
    R=json.load(open(p))
    if R.get('small'): return
    old=APP
    for t in R['turns']: new=t['files']; t['files']={f:c for f,c in new.items() if old.get(f)!=c}|{f:None for f in old if f not in new}; old=new
    R['files']={f:c for f,c in R['files'].items() if APP.get(f)!=c}|{f:None for f in APP if f not in R['files']}; R['small']=1
    json.dump(R,open(p+'.s','w')); os.replace(p+'.s',p)
if __name__=='__main__':
    # With the 3 GB of rig.py two Opus sessions were killed, because they ran the tests several times at once. The later option counts.
    login=rig.login; rig.login=lambda w:['--memory','8g']+login(w)
    out=sys.argv[1]; whole=rig.session
    def one(s,o,stop):
        whole(s,o,stop); p=f"{o}/{s['id']}.json"
        if os.path.exists(p): shrink(p)
    rig.session=one; rig.run(SETS[sys.argv[2]],out,parallel=3)
