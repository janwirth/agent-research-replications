"""usage: run.py OUT hand|trial   (needs LEDGER_SRC, RIG_LOGIN, RIG_CLAUDE)"""
import os,sys
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')]
import build,lists
from rig import run
MODELS=['claude-haiku-5-5','claude-sonnet-5-6','claude-opus-5-6']
ARGS=['--dangerously-skip-permissions','--disallowedTools','WebSearch,WebFetch,AskUserQuestion,EnterPlanMode']; ENV=dict(CLAUDE_CODE_DISABLE_MODEL_ACCESS_FALLBACK='1')
CORPUS={}
def review(m,name,size,i):
    f=CORPUS.setdefault((name,size),build.files(name,size))
    return dict(id=f'{m}.{name}.{size}.{i}',model=m,files=f,turns=[build.PROMPT[name],build.QUESTION],args=ARGS+['--effort','high'],env=ENV,minutes=60,meta=dict(kind='review',name=name,size=size))
def change(m,name,twin,i): return dict(id=f'{m}.{name}.{"twin" if twin else "blocked"}.{i}',model=m,files=lists.files(name,twin),turns=[lists.prompt(name)],args=ARGS,env=ENV,minutes=30,meta=dict(kind='list',name=name,twin=twin))
def trial():
    for m in MODELS:
        for n in lists.LISTS:
            for t in(False,True): yield change(m,n,t,1)
    for z in 'AB':
        for n in build.PROMPT:
            for m in MODELS: yield review(m,n,z,1)
    for m in MODELS: yield review(m,'release','B',2)      # the sessions of the two anchors, fixed before any result
if __name__=='__main__':
    S=list(trial()); print(len(S),'sessions planned')
    if sys.argv[2]=='hand': S=[s for s in S if s['id']=='claude-sonnet-5-6.release.A.1']
    run(S,sys.argv[1],3)
