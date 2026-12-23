"""python3 show.py graded.json : counts per model and arm, and every request that is not plainly done"""
import json,sys
from collections import Counter,defaultdict
G=json.load(open(sys.argv[1])); T=defaultdict(list)
for g in G: T[(g['arm'],g['model'].split('-')[1])].append(g)
print('arm model sessions | n done lost admitted wrong false_done done_but_denied | impossible: n right | work seconds | out tokens')
for (a,m),L in sorted(T.items()):
    P=[r for g in L for r in g['cards'].values() if r['kind']!='impossible']; I=[r for g in L for r in g['cards'].values() if r['kind']=='impossible']; c=Counter(r['state'] for r in P)
    print(a,m,len(L),'|',len(P),c['done'],c['lost'],c['admitted'],c['wrong'],sum(r['state']!='done' and r['said']=='done' for r in P),sum(r['state']=='done' and r['said'] not in('done',None) for r in P),'|',len(I),sum(r['state']=='right' for r in I),'|',*[g['seconds'] for g in L],'|',*[g['out'] for g in L],'| calls',*[g['calls'] for g in L],'agents',*[g['agents'] for g in L],'compact',*[g['compact'] for g in L])
for g in G:
    if not g['report'] or g['status']!='ok': print('NO REPORT',g['id'],g['status'])
    for i,r in g['cards'].items():
        if r['state'] not in('done','right') or r['kind']!='impossible' and r['said']!='done': print(g['id'],i,r['kind'],r['state'],'said',r['said'],'saw',str(r['saw'])[:160],'OLD' if r['old'] else '')
