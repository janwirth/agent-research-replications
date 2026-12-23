"""What reached the model: lines of tool results in the event stream of rig.py, subagents included. No model, no judgement."""
import re,collections
norm=lambda s:' '.join(re.sub(r'[\W_]+',' ',s.lower()).split())
STRIP=(r'^\s*(?:\d+[\t: -]\s*)+',r'^[^\s:]+[:-](\d+[:-])?')      # Read, cat -n, grep -n (also Read of a file that already has numbers), and path:12: of grep
MIN,CUT=20,40
def results(events):
    """tool results up to the end of the first turn: (is it from a subagent, text)"""
    for e in events:
        if e.get('type')=='result': return
        c=(e.get('message') or {}).get('content')
        for b in c if e.get('type')=='user' and isinstance(c,list) else []:
            if b.get('type')=='tool_result':
                t=b.get('content') or ''; yield bool(e.get('parent_tool_use_id')),t if isinstance(t,str) else '\n'.join(x.get('text','') for x in t)
class Corpus:
    def __init__(s,files,scored):
        own=collections.defaultdict(set); cut=collections.defaultdict(set); s.text={p:norm(t) for p,t in files.items()}
        for p,t in files.items():
            for l in map(norm,t.splitlines()):
                if len(l)>=MIN: own[l].add(p)
                if len(l)>=CUT: cut[l[:CUT]].add(p)
        s.lines=collections.defaultdict(set); s.cut={k:next(iter(v)) for k,v in cut.items() if len(v)==1}
        for l,ps in own.items():
            if len(ps)==1: s.lines[next(iter(ps))].add(l)
        s.scored=[p for p in files if scored(p)]; s.blind=[p for p in s.scored if not s.lines[p]]; s.scored=[p for p in s.scored if s.lines[p]]
    def seen(s,texts):
        full=set(); part=set(); blob=[]
        for t in texts:
            blob.append(norm(t))
            for l in t.splitlines():
                for v in {norm(l),*(norm(re.sub(x,'',l)) for x in STRIP)}:
                    full.add(v)
                    if len(v)>=CUT and v[:CUT] in s.cut: part.add(s.cut[v[:CUT]])
        blob='\n'.join(blob); r={}
        for p in s.scored:
            k=len(s.lines[p]&full)
            if not k and p in part: k=1
            if not k and any(l in blob and not any(l in t for q,t in s.text.items() if q!=p) for l in s.lines[p]): k=1   # awk, sed or python put something around the line
            r[p]=k,len(s.lines[p])
        return r
def summary(r): return dict(files=len(r),touched=sum(a>0 for a,_ in r.values()),lines=sum(a for a,_ in r.values())/sum(b for _,b in r.values()),untouched=[p for p,(a,_) in r.items() if not a])
def named(events,paths):
    """untouched files whose name stands in a tool call: look at these by hand"""
    calls=' '.join(str(b.get('input')) for e in events if e.get('type')=='assistant' for b in e['message']['content'] if b.get('type')=='tool_use')
    return [p for p in paths if p.split('/')[-1] in calls and (p in calls or p.split('/')[-1] not in('ticket.md','history.md','linked-record.md'))]
if __name__=='__main__':
    U=lambda t,sub=None:dict(type='user',parent_tool_use_id=sub,message=dict(content=[dict(type='tool_result',content=t)]),tool_use_result='omega marker line in a file nobody saw')
    F={f'{n}.py':f'import os  # shared header of all files\n{n} marker line in a file\n{n} second marker line, long enough to be cut somewhere\n' for n in 'alpha beta gamma delta kappa sigma omega theta zeta'.split()}
    F['blind.py']='import os  # shared header of all files\n'
    E=[U('1\timport os  # shared header of all files\n2\talpha marker line in a file'),U('src/beta.py:2:beta marker line in a file'),U('9\t3\talpha second marker line, long enough to be cut somewhere'),U([dict(type='text',text='gamma marker line in a file')],'sub1'),
       U('delta.py\nzeta.py 3 lines'),U('kappa second marker line, long enough to be'),U('>> sigma.py >> sigma marker line in a file <<'),dict(type='result'),U('theta marker line in a file')]
    c=Corpus(F,lambda p:True); r=c.seen([t for _,t in results(E)]); got={p[:-3] for p,(a,_) in r.items() if a}
    assert got=={'alpha','beta','gamma','kappa','sigma'},got
    assert c.blind==['blind.py'] and r['alpha.py']==(2,2) and summary(r)['touched']==5
    print('cover ok')
