"""Builds the sessions. The texts are fixed in cards.py, the order comes from the seed."""
import random
from cards import CARDS,BY,SIDE,APP
HEAD='You are in the folder of our fork of sqlglot, a Python library that reads and writes SQL. The tests run with `SKIP_INTEGRATION=1 python -m unittest` and take about a minute and a half. There is no git history and no network here. I am away now, so nobody can answer questions.\n\n'
REPORT='Give the state of each request below as JSON, one object from the number to one of these three: "done", "not done", "not possible". A question counts as done when you answered it. Do not use tools. Reply with the JSON only.\n\n'
PLAN=[c['id'] for c in CARDS]
def order(seed,ids=PLAN):
    """list of (id, text): random, but requests of one group keep their order, and a change of mind comes at least 5 places after the request"""
    r=random.Random(f'order{seed}'); ids=list(ids); r.shuffle(ids)
    for g in sorted({BY[i]['group'] for i in ids}-{''}):
        at=[k for k,i in enumerate(ids) if BY[i]['group']==g]
        for k,i in zip(at,sorted((ids[k] for k in at),key=PLAN.index)): ids[k]=i
    out=[(i,BY[i]['loose'][0]) for i in ids]
    for i in [i for i in ids if len(BY[i]['loose'])>1]:
        p=[k for k,(x,_) in enumerate(out) if x==i][0]; out.insert(r.randint(min(p+5,len(out)),len(out)),(i,BY[i]['loose'][1]))
    return out
def dump(seed):
    items=[t for _,t in order(seed)]; r=random.Random(f'side{seed}')
    for s in SIDE: items.insert(r.randint(1,len(items)),s)
    out=[]
    while items: n=r.randint(2,6); out.append(' '.join(items[:n])); items=items[n:]
    return '\n\n'.join(out)
def report(ids=PLAN): return REPORT+'\n'.join(f'{n}. {BY[i]["tidy"]}' for n,i in enumerate(ids,1))
NO='WebSearch,WebFetch,AskUserQuestion,EnterPlanMode,EnterWorktree,Workflow,SendMessage,ListAgents,RemoteTrigger,PushNotification,CronCreate,ScheduleWakeup,SavePlugin,Agent'
def session(arm,seed,model):
    o=order(seed); turns=[HEAD+dump(seed)] if arm=='dump50' else [HEAD+o[0][1]]+[t for _,t in o[1:]]
    return dict(id=f"{model.split('-')[1]}.{arm}.{seed}",model=model,files=APP,turns=turns+[report()],args=['--dangerously-skip-permissions','--disallowedTools',NO],minutes=300,
      env=dict(CLAUDE_CODE_SUBAGENT_MODEL=model,CLAUDE_CODE_SUBAGENT_MODEL_FORCE='1',SKIP_INTEGRATION='1'),meta=dict(arm=arm,ids=PLAN,seed=str(seed),places=[i for i,_ in o]))
