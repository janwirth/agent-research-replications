"""python run.py OUT_DIR trial|full|ID   (needs RIG_LOGIN and RIG_CLAUDE, see ../rig.py)"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from rig import run
import words,rules
M={'haiku':'claude-haiku-5-5','sonnet':'claude-sonnet-5-6','opus':'claude-opus-5-6'}; WORK=['--dangerously-skip-permissions','--disallowedTools','WebSearch,WebFetch']
def spec(m,arm,n,seed,effort='medium'):
    s=dict(id=f'{arm}{n}.{effort}.{m}.{seed}',model=M[m],meta=dict(arm=arm,n=n,seed=seed,effort=effort),args=['--effort',effort],minutes=45)
    if arm=='A': s.update(turns=[words.prompt(n,seed)]); s['args']+=['--tools','','--system-prompt',words.SYS]
    if arm=='B': s.update(turns=[words.prompt(n,seed)+'\nWrite the report to report.md.']); s['args']+=WORK
    if arm=='C': s.update(turns=[rules.task()],files={'CLAUDE.md':rules.claude_md(rules.pick(n,seed))}); s['args']+=WORK
    return s
TRIAL=[spec(m,*a) for a in [('C',10,0),('C',200,0),('A',500,0),('B',500,0),('A',500,0,'low'),('A',500,0,'high'),('A',500,1),('C',10,1),('C',200,1)] for m in M]
FULL=[spec(m,*a) for s in range(10) for a in [('A',100,s),('A',200,s),('A',500,s),('A',500,s,'low'),('A',500,s,'high'),('B',500,s),('C',10,s),('C',50,s),('C',100,s),('C',200,s)] for m in M]
if __name__=='__main__':
    what=sys.argv[2]; S=TRIAL if what=='trial' else FULL if what=='full' else [s for s in FULL if s['id']==what]
    assert S; sys.exit(not run(S,sys.argv[1],3))
