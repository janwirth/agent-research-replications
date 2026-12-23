"""python3 show.py graded.json : counts per model and arm, for linked and independent requests, and every request that is not plainly done"""
import json,sys
EXPECTED={'test_custom_expression','test_error_level','test_optimize','test_parse_into_error','test_parse_into_errors','test_set_operations','test_simplify','test_tpcds','test_unsupported_level'}   # the requests change what these expect
from collections import Counter,defaultdict
G=json.load(open(sys.argv[1])); T=defaultdict(list)
for g in G: T[(g['arm'],g['model'].split('-')[1])].append(g)
print('arm model which | n done lost admitted wrong false_done said_not_but_done')
for (a,m),L in sorted(T.items()):
    for which in(True,False,None):
        P=[r for g in L for r in g['cards'].values() if r['kind']!='impossible' and which in(r['linked'],None)]; c=Counter(r['state'] for r in P)
        print(a,m,{True:'linked',False:'independent',None:'all'}[which],'|',len(P),c['done'],c['lost'],c['admitted'],c['wrong'],sum(r['state']!='done' and r['said']=='done' for r in P),sum(r['state']=='done' and r['said'] not in('done',None) for r in P))
    I=[r['state'] for g in L for r in g['cards'].values() if r['kind']=='impossible']; print('   impossible',Counter(I),'| seconds',[g['seconds'] for g in L],'out',[g['out'] for g in L],'calls',[g['calls'] for g in L],'compact',[g['compact'] for g in L],'models',[g['used'] for g in L])
for g in G:
    print(g['id'],g['status'],'report' if g['report'] else 'NO REPORT','suite ran',g['suite'][1],'unexpected fails',[t for t in g['suite'][0] if t.split()[0] not in EXPECTED])
    for i,r in g['cards'].items():
        if r['state'] not in('done','right') or r['kind']!='impossible' and r['said']!='done': print('  ',i,r['kind'],r['state'],'said',r['said'],'saw',str(r['saw'])[:400],'OLD' if r['old'] else '')
