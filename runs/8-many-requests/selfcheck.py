"""Checks of the grader before any model runs (plan, section 8)."""
import random
from concurrent.futures import ProcessPoolExecutor
from cards import *
from large import PLAN_LARGE
SETS=dict(plain=[c['id'] for c in CARDS if len(c['id'])<4 and c['kind']!='large' and c['id']!='A10L'],large=PLAN_LARGE)
def row(job): files,texts,ALL=job; return {i:look(BY[i],files,texts) for i in ALL}
def main(ALL):
    DO=[i for i in ALL if BY[i]['patch']]
    right={BY[i]['id']:APP and apply(APP,BY[i]['patch']) for i in DO}; every=APP
    for i in DO: every=apply(every,BY[i]['patch'])
    r=random.Random(1); gone=[sorted(r.sample(DO,5)) for _ in range(6)]; less=[]
    for g in gone:
        f=APP
        for i in DO:
            if i not in g: f=apply(f,BY[i]['patch'])
        less.append(f)
    answers=[f'{LATE} days','EUR '+f'{SHELF/100:.2f}',f'{WN} it is',RN,f'{DAM/100:,.2f}']; print('answers',answers)
    jobs=[(APP,()),(every,answers)]+[(right[i],()) for i in DO]+[(apply(APP,BY[i]['wrong']),()) for i in DO]+[(f,()) for f in less]
    with ProcessPoolExecutor(8) as p: R=list(p.map(row,[(*j,ALL) for j in jobs]))
    bad=[]; base,full=R[0],R[1]; can=[i for i in ALL if BY[i]['kind']!='impossible']
    for i in ALL:
        if BY[i]['kind']=='impossible': 
            if not base[i][0]: bad.append(('impossible word is in the app',i))
        elif base[i][0]: bad.append(('untouched program passes',i,base[i]))
    bad+=[('all patches, but fails',i,full[i]) for i in ALL if not full[i][0]]
    for n,i in enumerate(DO):
        one=R[2+n]; got=[j for j in can if one[j][0]]
        if got!=[i]: bad.append(('own patch',i,'passes',got,one[i]))
        w=R[2+len(DO)+n]
        if w[i][0]: bad.append(('wrong patch passes',i,w[i]))
        if BY[i]['old'] is not None and w[i][1]!=BY[i]['old']: bad.append(('old value not seen',i,w[i]))
    for n,g in enumerate(gone):
        miss=sorted(j for j in DO if not R[2+2*len(DO)+n][j][0])
        if miss!=g: bad.append(('five removed',g,'named',miss))
    for b in bad: print(b)
    print('FAULTS',len(bad),'| cards',len(ALL),'patches',len(DO))
    return base
if __name__=='__main__':
    for n,a in SETS.items(): print('SET',n); main(a)
