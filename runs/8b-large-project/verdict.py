"""python3 verdict.py graded.json : the gaps of RULES.md in points, each with its 95% interval (10,000 draws of requests and sessions)"""
import json,random,sys
G=json.load(open(sys.argv[1])); r=random.Random(8); MODELS=sorted({g['model'] for g in G})
IDS=[i for i,c in G[0]['cards'].items() if c['kind']!='impossible']; LINKED=[i for i in IDS if G[0]['cards'][i]['linked']]; ALONE=[i for i in IDS if i not in LINKED]
def runs(m,arm): return [{i:g['cards'][i]['state']!='done' for i in IDS} for g in G if g['model']==m and g['arm']==arm]
def share(sessions,ids): return 100*sum(s[i] for s in sessions for i in ids)/(len(sessions)*len(ids)) if sessions else 0
pick=lambda l:[r.choice(l) for _ in l]
def interval(f): x=sorted(f() for _ in range(10000)); return round(x[250],1),round(x[9749],1)
def gap(models,ids,sess): return sum(share(sess(runs_[m,'dump50']),ids)-share(sess(runs_[m,'turns50']),ids) for m in models)/len(models)
runs_={(m,a):runs(m,a) for m in MODELS for a in('dump50','turns50')}; same=lambda l:l
if __name__=='__main__':
    for name,ms in[('all three',MODELS)]+[(m,[m]) for m in MODELS]: print('dump50 minus turns50, not done:',name,round(gap(ms,IDS,same),1),interval(lambda:gap(ms,pick(IDS),pick)))
    def split(a,b,sess): return sum(share(sess(runs_[m,'dump50']),a)-share(sess(runs_[m,'dump50']),b) for m in MODELS)/len(MODELS)
    print('linked minus independent, not done in dump50:',round(split(LINKED,ALONE,same),1),interval(lambda:split(pick(LINKED),pick(ALONE),pick)))
    for m in MODELS: print(m,'done in dump50',round(100-share(runs_[m,'dump50'],IDS),1),'in turns50',round(100-share(runs_[m,'turns50'],IDS),1))
