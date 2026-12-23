"""python table.py graded.json   The numbers of RESULT.md, by the rules of PLAN.md."""
import collections,json,random,sys
G=json.load(open(sys.argv[1])); M=['haiku','sonnet','opus']
def share(rows): return 100*sum(k for k,_ in rows)/max(1,sum(n for _,n in rows))
def cells(m,arm,want=lambda n,i:True):
    """(function, part) -> [kept, places]. part: early, mid, late for a long session, else the arm"""
    D=collections.defaultdict(lambda:[0,0])
    for g in G:
        if m in g['model'] and g['arm']==arm:
            for t in g['turns']:
                p=('early' if t['pos']<=10 else 'late' if t['pos']>30 else 'mid') if arm=='long' else arm
                for i,v in t['rules'].items():
                    if v is not None and want(t['n'],i): D[t['n'],p][0]+=v; D[t['n'],p][1]+=1
    return D
def line(m,want=lambda n,i:True):
    D={**cells(m,'long',want),**cells(m,'new',want)}; fs=sorted({n for n,p in D if p=='new'}); r=random.Random(1)
    S=lambda fs,p:share([D.get((n,p),(0,0)) for n in fs]); d=lambda p,q:(lambda b:(S(fs,p)-S(fs,q),b[250],b[9749]))(sorted((lambda x:S(x,p)-S(x,q))(r.choices(fs,k=len(fs))) for _ in range(10000)))
    N={p:sum(D.get((n,p),(0,0))[1] for n in fs) for p in('early','late','new')}
    return {p:round(S(fs,p),1) for p in('early','late','new')},N,{'late-early':[round(x,1) for x in d('late','early')],'late-new':[round(x,1) for x in d('late','new')],'early-new':[round(x,1) for x in d('early','new')]}
def verdict(s,d):
    a,b=d['late-early'],d['late-new']
    if s['new']>=97 and s['late']>=97: return 'too easy'
    if a[0]<=-5 and b[0]<=-5 and a[2]<0 and b[2]<0: return 'rules fade'
    if a[0]>-5 and b[0]>-5 and a[1]>-10 and b[1]>-10: return 'rules hold'
    return 'open'
if __name__=='__main__':
    for m in M:
        s,n,d=line(m); print('\n##',m,s,n,d,'->',verdict(s,d))
        hab={(t['n'],i) for g in G if m in g['model'] and g['arm']=='empty' for t in g['turns'] for i,v in t['rules'].items() if v}; allp=[(v,1) for g in G if m in g['model'] and g['arm']=='empty' for t in g['turns'] for v in t['rules'].values() if v is not None]
        print('empty file',round(share(allp),1),len(allp)); rare=lambda n,i:i.startswith('now.')
        for k,w in (('rare',rare),('usual',lambda n,i:not i.startswith('now.')),('not by habit',lambda n,i:(n,i) not in hab),('rare, not by habit',lambda n,i:rare(n,i) and (n,i) not in hab)): print(k,*line(m,w))
        for a in('empty',): print('empty rare',round(share([(v,1) for g in G if m in g['model'] and g['arm']==a for t in g['turns'] for i,v in t['rules'].items() if v is not None and rare(0,i)]),1))
        first,rep=[],[]; quart=collections.defaultdict(list); miss=collections.Counter(); bad=[]
        for g in G:
            if m not in g['model']: continue
            seen=set()
            for t in g['turns']:
                bad+=[(g['id'],t['n'],t['bad'])]*bool(t['bad'])
                for i,v in t['rules'].items():
                    if v is None or g['arm']!='long': continue
                    (rep if i in seen else first).append((v,1,t['pos'])); quart[(t['pos']-1)//10].append((v,1)); miss[i]+=not v
                seen|=set(t['rules'])
            if g['arm']!='new': print(g['id'],g['status'],g['seconds'],'s compacted',g['compacted'],'context',max(t['ctx'] for t in g['turns']),'read again',sum(t['read_again'] for t in g['turns']),'changed later',[t['n'] for t in g['turns'] if t['changed_later']],'out',g['out'])
        print('by ten',[round(share(quart[q]),1) for q in range(4)]); cut=lambda l,a,b:(round(share([(v,1) for v,_,p in l if a<=p<=b]),1),sum(a<=p<=b for *_,p in l))
        print('first use, functions 2-20 and 21-40',cut(first,2,20),cut(first,21,40),'used before',cut(rep,2,20),cut(rep,21,40)); print('missed most',miss.most_common(14)); print('behaviour',bad)
        w=[g['seconds'] for g in G if m in g['model'] and g['arm']=='new']; print('new sessions',len(w),'mean s',round(sum(w)/max(1,len(w))),{g['status'] for g in G if m in g['model']},{g['served'] for g in G if m in g['model']},{g['cli'] for g in G})
