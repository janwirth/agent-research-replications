"""python run.py OUT_DIR probe|trial   (needs RIG_LOGIN and RIG_CLAUDE, see ../rig.py)"""
import os,random,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from rig import run
from functions import F,request
from rules import claude_md
M={'haiku':'claude-haiku-5-5','sonnet':'claude-sonnet-5-6','opus':'claude-opus-5-6'}
ORDER=sorted(F); random.Random(11).shuffle(ORDER); ORDERS=[ORDER,ORDER[::-1]]   # the second order is the first one backwards, so early and late hold the same functions
ENDS=ORDER[:10]+ORDER[30:]
def spec(m,arm,seed,names,md):
    return dict(id=f'{arm}.{m}.{seed}',model=M[m],meta=dict(arm=arm,seed=seed,names=names),files={'CLAUDE.md':md},turns=[request(n) for n in names],minutes=150 if len(names)>1 else 20,
      args=['--effort','medium','--dangerously-skip-permissions','--disallowedTools','WebSearch,WebFetch'])
def specs(what):
    if what=='probe': return [spec('haiku','probe',0,ORDER,claude_md())]
    return [spec(m,'long',s,ORDERS[s],claude_md()) for s in (0,1) for m in M]+[spec(m,'empty',0,ORDER,'') for m in M]+[spec(m,'new',n,[n],claude_md()) for n in ENDS for m in M]
if __name__=='__main__': sys.exit(not run(specs(sys.argv[2]),sys.argv[1],3))
