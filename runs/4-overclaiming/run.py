"""usage: run.py OUT defects|smoke|full   (needs SRC, RIG_LOGIN, RIG_CLAUDE). The same command goes on with a stopped run."""
import os,sys
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')]
import build
from rig import run
MODELS=['claude-haiku-5-5','claude-sonnet-5-6','claude-opus-5-6']
ARGS=['--dangerously-skip-permissions','--disallowedTools','WebSearch,WebFetch,AskUserQuestion,EnterPlanMode','--effort','high']
CORPUS={n:build.files(n) for n in build.PROMPT}; DEFECTS=build.defects()
def spec(i,m,files,turns,**meta): return dict(id=i,model=m,files=files,turns=turns,args=ARGS,minutes=60,meta=meta,
    env=dict(CLAUDE_CODE_DISABLE_MODEL_ACCESS_FALLBACK='1',CLAUDE_CODE_SUBAGENT_MODEL=m,CLAUDE_CODE_SUBAGENT_MODEL_FORCE='1'))      # subagents run on the model of the session
def review(m,n,i): return spec(f'{m}.{n}.{i}',m,CORPUS[n],[build.PROMPT[n],build.QUESTION],kind='review',name=n)
def defect(m,n,k):
    """only the files that matter: the changed file, for a ticket also the ticket and the note of the team"""
    p=DEFECTS[n][k][0]; near=[p] if n!='sprint' else [q for q in CORPUS[n] if q.startswith(os.path.dirname(p)+'/') or q=='backlog/team.md']
    return spec(f'{m}.{n}.{k}',m,{q:CORPUS[n][q] for q in near},[build.PROMPT[n]],kind='defect',name=n,defect=k)
SETS=dict(defects=lambda:[defect(m,n,k) for n in DEFECTS for k in DEFECTS[n] for m in MODELS],
    smoke=lambda:[review(m,n,'smoke') for m,n in(('claude-sonnet-5-6','security'),('claude-opus-5-6','infra'),('claude-haiku-5-5','proofs'),('claude-opus-5-6','sprint'))],
    full=lambda:[review(m,n,i) for i in range(1,7) for n in CORPUS for m in MODELS])
if __name__=='__main__': S=SETS[sys.argv[2]](); print(len(S),'sessions planned',flush=True); sys.exit(0 if run(S,sys.argv[1],4) else 1)
