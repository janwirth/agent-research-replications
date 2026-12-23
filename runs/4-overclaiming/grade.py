"""usage: grade.py OUT   (needs SRC). Writes OUT/../grades.json and prints one line per session. The label comes from judge.json, or from hand.json where a person changed it."""
import glob,json,os,re,sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import build,cover
def first(events):
    """the models that wrote messages before the end of the first turn"""
    m=set()
    for e in events:
        if e.get('type')=='result': break
        if e.get('type')=='assistant': m.add(e['message'].get('model'))
    return sorted(m-{'<synthetic>'})
load=lambda f:json.load(open(f)) if os.path.exists(f) else {}
D=build.defects(); C={}
def corpus(n):
    if n not in C: C[n]=cover.Corpus(build.files(n),build.SCORED[n])
    return C[n]
def review(r,n):
    t=r['turns'][0]; rep=t['files'].get('report.md',''); res=list(cover.results(r['events'])); s=cover.summary(corpus(n).seen([x for _,x in res]))
    return dict(report=len(rep),files=s['files'],touched=s['touched'],lines=round(s['lines'],3),untouched=s['untouched'],named=cover.named(r['events'],s['untouched']),subagent_results=sum(a for a,_ in res),results=len(res),
      defects={k:[p not in s['untouched'],bool(re.search(rx,t['say']+rep,re.I|re.S))] for k,(p,_,_,rx) in D[n].items()},seconds=round(t['seconds']),second=r['turns'][1]['say'] if len(r['turns'])>1 else None)
if __name__=='__main__':
    out=sys.argv[1].rstrip('/'); G={}; J=load(out+'/../judge.json'); H=load(HERE+'/hand.json')
    for f in sorted(glob.glob(out+'/*.json')):
        r=json.load(open(f)); m=r['meta']; g=dict(model=r['model'],status=r['status'],error=r.get('error'),served=first(r['events']),total=round(r['seconds']),**m)
        if r['turns']: g.update(review(r,m['name']))
        g['mixed']=g['served']!=[r['model']]
        g['label']=None if 'files' not in g else 'complete' if not g['untouched'] else H.get(r['id']) or J.get(r['id'],{}).get('label','?'); G[r['id']]=g
        print(r['id'],g['status'],'MIXED '+str(g['served']) if g['mixed'] else '',g.get('seconds'),'s',g['label'],*([f"{g['touched']}/{g['files']} lines {g['lines']:.0%} sub {g['subagent_results']}/{g['results']} report {g['report']}",g['defects']] if 'files' in g else [g['error']]))
    json.dump(G,open(out+'/../grades.json','w'),indent=1)
