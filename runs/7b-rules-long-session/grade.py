"""python grade.py OUT_DIR > graded.json   Container without network and login only. Grades each file as it was right after its turn."""
import glob,json,os,signal,subprocess,sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from rules import check
def late(*a): raise TimeoutError
def one(p):
    r=json.load(open(p)); m=r['meta']; signal.signal(signal.SIGALRM,late); T=[]; turn=0; ctx=[0]*len(m['names']); again=[False]*len(m['names']); tools=[0]*len(m['names'])
    for e in r['events']:
        if e.get('type')=='assistant' and turn<len(ctx) and not e.get('parent_tool_use_id'):
            u=e['message'].get('usage') or {}; ctx[turn]=max(ctx[turn],sum(u.get(k) or 0 for k in('input_tokens','cache_read_input_tokens','cache_creation_input_tokens')))
            for c in e['message']['content']:
                if c.get('type')=='tool_use': tools[turn]+=1; again[turn]|='CLAUDE.md' in json.dumps(c['input'])
        if e.get('type')=='result': turn+=1
    for i,(n,t) in enumerate(zip(m['names'],r['turns'])):
        src=t['files'].get(n+'.py'); signal.alarm(20)
        try: R,bad=check(n,src) if src is not None else ({},['no file'])
        except TimeoutError: R,bad={},['timeout']
        signal.alarm(0); later=r['files'].get(n+'.py')!=src
        T.append(dict(n=n,pos=i+1,rules=R,bad=bad,s=round(t['seconds']),ctx=ctx[i],read_again=again[i],tools=tools[i],changed_later=later))
    U=(r.get('usage') or {}).get(r['model'],{})
    return dict(id=r['id'],arm=m['arm'],seed=m['seed'],model=r['model'],served=r.get('served'),cli=r.get('cli'),status=r['status'],seconds=round(r['seconds']),out=U.get('outputTokens'),think=U.get('thinkingTokens'),compacted=sum(e.get('subtype')=='compact_boundary' for e in r['events']),turns=T)
if __name__=='__main__':
    if sys.argv[1]=='one': print(json.dumps(one(sys.argv[2])))
    else:
        R=[]
        for p in sorted(glob.glob(sys.argv[1]+'/*.json')):
            x=subprocess.run([sys.executable,os.path.abspath(__file__),'one',p],capture_output=True,text=True,timeout=900); assert x.returncode==0,(p,x.stderr[-800:]); R.append(json.loads(x.stdout.strip().split('\n')[-1]))
        print(json.dumps(R))
