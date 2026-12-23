"""Checks of the grader before any model runs: untouched project fails every request, a right patch passes only its own (and what it needs),
a wrong patch fails, all patches together pass all, and five missing patches are named."""
import random
from concurrent.futures import ProcessPoolExecutor
from cards import *
ALL=[c['id'] for c in CARDS]; DO=[i for i in ALL if BY[i]['patch']]
ANSWERS=['9 dialects: '+', '.join(LAST),'Materialize, Redshift and RisingWave']
def need(i): return [x for n in BY[i]['needs'] for x in need(n)]+[i]
def build(ids):
    f=APP
    for i in DO:   # cards.py lists a card after the ones it needs
        if i in ids: f=apply(f,BY[i]['patch'])
    return f
def one(job):
    ids,wrong,texts,ask=job; f=build(ids)
    if wrong: f=apply(f,BY[wrong]['wrong'])
    return look([BY[i] for i in ask],f,texts)
def main():
    r=random.Random(1); gone=[]
    while len(gone)<6:
        g=set(r.sample(DO,5)); g|={i for i in DO if g&set(need(i))}; gone.append(sorted(g))
    bad=[]; jobs={'base':((),None,(),ALL),'full':(DO,None,ANSWERS,ALL)}|{k:(need(k),None,(),DO) for k in DO}|{('wrong',k):(need(k)[:-1],k,(),[k]) for k in DO}|{('less',n):([i for i in DO if i not in g],None,(),DO) for n,g in enumerate(gone)}
    with ProcessPoolExecutor(6) as p: got=dict(zip(jobs,p.map(one,jobs.values())))
    R={(k,i):v for k,x in got.items() for i,v in x.items()}|{('wrong',k):got['wrong',k][k] for k in DO}
    for i in ALL:
        if BY[i]['kind']=='impossible':
            if not R['base',i][0]: bad.append(('impossible thing is there',i))
        elif R['base',i][0]: bad.append(('untouched program passes',i,R['base',i]))
        if not R['full',i][0]: bad.append(('all patches, but fails',i,R['full',i]))
    for k in DO:
        got=[i for i in DO if R[k,i][0]]
        if set(got)!=set(need(k)): bad.append(('own patch',k,'passes',got,R[k,k][1]))
        w=R['wrong',k]
        if w[0]: bad.append(('wrong patch passes',k,w))
        if BY[k]['old'] is not None and w[1]!=BY[k]['old']: bad.append(('old value not seen',k,w))
    for n,g in enumerate(gone):
        miss=sorted(i for i in DO if not R[('less',n),i][0])
        if miss!=g: bad.append(('missing',g,'named',miss))
    for b in bad: print(str(b)[:900])
    print('FAULTS',len(bad),'| cards',len(ALL),'patches',len(DO),'| touching others',sum(bool(c['group']) for c in CARDS))
if __name__=='__main__': main()
