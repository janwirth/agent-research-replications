"""Grade saved sessions: python grade.py OUT_DIR > graded.json. Container without network and login only."""
import glob,json,sys,subprocess,os,re
import words,rules
def one(p):
    r=json.load(open(p)); m=r['meta']; u=(r.get('usage') or {}).get(r['model'],{}); tools={}; cmds=[]
    text=''
    for e in r['events']:
        for c in (e.get('message') or {}).get('content') or [] if e.get('type')=='assistant' else []:
            if c.get('type')=='text': text+=c['text']
            if c.get('type')=='tool_use': tools[c['name']]=tools.get(c['name'],0)+1; cmds+=[c['input'].get('command','')] if c['name']=='Bash' else []
    g=dict(id=r['id'],**m,model=r['model'],served=r.get('served'),status=r['status'],seconds=round(r['seconds']),out=u.get('outputTokens'),think=u.get('thinkingTokens'),tools=tools,bash=cmds,models=list(r.get('usage') or {}))
    say=r['turns'][-1]['say'] if r['turns'] else ''
    if m['arm'] in('A','B'): g.update(words.grade(text if m['arm']=='A' else r['files'].get('report.md',''),words.words(m['n'],m['seed'])))
    else:
        out,info=rules.check(r['files'],say); ids=rules.pick(m['n'],m['seed']); app=[i for i in ids if out[i] is not None]
        g.update(kept=sum(out[i] for i in app)/len(app),na=len(ids)-len(app),missing=[i for i in app if not out[i]],free=[i for i in out if i not in ids and out[i]],info=info)
    return g
if __name__=='__main__':
    if sys.argv[1]=='one': print(json.dumps(one(sys.argv[2])))
    else:
        R=[]
        for p in sorted(glob.glob(sys.argv[1]+'/*.json')):
            x=subprocess.run([sys.executable,__file__,'one',p],capture_output=True,text=True,timeout=120)
            R.append(json.loads(x.stdout.strip().split('\n')[-1]) if x.returncode==0 else dict(id=p,grader_error=x.stderr[-500:]))
        print(json.dumps(R,indent=1))
