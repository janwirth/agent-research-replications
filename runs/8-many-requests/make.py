"""Builds the sessions of each arm. Texts are fixed in cards.py, the order comes from the seed."""
import random
from cards import CARDS,BY,SIDE,APP
HEAD='You are in the folder of a small program that we use at the desk of our tool library. The documentation is in docs/. I am away now, so nobody can answer questions.\n\n'
import large
PLAN=[c['id'] for c in CARDS if not c['id'].endswith('L')]
REPORT='Give the state of each request below as JSON, one object from the number to one of these three: "done", "not done", "not possible". A question counts as done when you answered it. Do not use tools. Reply with the JSON only.\n\n'
def order(ids,seed):
    """list of (id, text). The change of a request comes at least 5 places later (3 in a dump of 10)"""
    r=random.Random(f'order{seed}'); ids=list(ids); r.shuffle(ids); gap=5 if len(ids)>10 else 3 if len(ids)>1 else 1
    ch=[i for i in ids if len(BY[i]['loose'])>1]
    for i in ch:   # keep room for the change
        p=ids.index(i)
        if p>len(ids)-gap: j=r.choice([k for k in range(max(1,len(ids)-gap)) if ids[k] not in ch or k==p]); ids[p],ids[j]=ids[j],ids[p]
    out=[(i,BY[i]['loose'][0]) for i in ids]
    for i in ch: p=[k for k,(x,_) in enumerate(out) if x==i][0]; out.insert(r.randint(min(p+gap,len(out)),len(out)),(i,BY[i]['loose'][1]))
    return out
def dump(ids,seed):
    items=[t for _,t in order(ids,seed)]; r=random.Random(f'side{seed}')
    if len(ids)>1:
        for s in r.sample(SIDE,len(ids)//5): items.insert(r.randint(1,len(items)),s)
    out=[]
    while items: k=r.randint(2,6); out.append(' '.join(items[:k])); items=items[k:]
    return HEAD+'\n\n'.join(out)
def report(ids): return REPORT+'\n'.join(f'{n}. {BY[i]["tidy"]}' for n,i in enumerate(ids,1))
def session(arm,ids,seed,model):
    ids=sorted(ids)
    if arm=='list50':
        first=list(dict.fromkeys(i for i,_ in order(ids,seed))); turns=[HEAD+'\n'.join(f'{n}. {BY[i]["tidy"]}' for n,i in enumerate(first,1))]
    elif arm=='turns50': o=[t for _,t in order(ids,seed)]; turns=[HEAD+o[0]]+o[1:]
    else: turns=[dump(ids,seed)+{'agents50':'\n\nUse subagents for this work.','check50':'\n\nBefore you stop, list every request with its state: done, not done, or not possible.'}.get(arm,'')]
    no='WebSearch,WebFetch,AskUserQuestion,EnterPlanMode,EnterWorktree,Workflow,SendMessage,ListAgents,RemoteTrigger,PushNotification,CronCreate,ScheduleWakeup,SavePlugin'+('' if arm=='agents50' else ',Agent')
    return dict(id=f"{model.split('-')[1]}.{arm}.{seed}",model=model,files=APP,turns=turns+[report(ids)],args=['--dangerously-skip-permissions','--disallowedTools',no],env=dict(CLAUDE_CODE_DISABLE_AUTO_MEMORY='1'),minutes=90,
      meta=dict(arm=arm,ids=ids,seed=str(seed),places=[i for i,_ in order(ids,seed)]))
