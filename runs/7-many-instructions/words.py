"""Arms A and B: the prompt, the words and their order come from the paper (paper.json)."""
import json,os,random,re
P=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'paper.json')))
SYS='You are a helpful assistant.'
def words(n,seed):
    if str(seed) in P['orders']: w=P['orders'][str(seed)]      # seeds 0 to 4: the same prompts as the paper
    else: w=sorted(P['orders']['0']); random.Random(seed).shuffle(w)
    return w[:n]
def prompt(n,seed): return P['prompt'].replace('{CONSTRAINTS}','\n'.join(f"{i+1}. Include the exact word: '{w}'." for i,w in enumerate(words(n,seed))))
ITEM=r"[ \t>*•\-\d.'\"`]*[A-Za-z]+(?: [A-Za-z]+)?[*'\"`]*[ \t]*"
LIST=re.compile(rf"(?:{ITEM}[,;\n]\s*(?:and\s+)?){{9,}}[ \t>*•\-\d.'\"`]*[A-Za-z]+")
def nolist(text,ws):
    cut=lambda m:'\n' if len({x.lower() for x in re.findall('[A-Za-z]+',m[0])}&ws)>=8 else m[0]
    return LIST.sub(cut,text)
def grade(text,ws):
    low=[w.lower() for w in ws]; has=lambda w,t:bool(re.search(rf'\b{re.escape(w)}\b',t)); raw=text.lower(); cut=nolist(text,set(low)).lower(); head=raw[:int(len(raw)*.9)]
    strict={x.strip('.,!?()[]{}":;*_') for x in re.sub(r'(\*{1,2}|_{1,2})(.*?)\1',r'\2',raw).split()}  # the rule in the paper's util.py
    n=len(low); return dict(kept=sum(has(w,cut) for w in low)/n,raw=sum(has(w,raw) for w in low)/n,strict=sum(w in strict for w in low)/n,
        missing=[w for w in ws if not has(w.lower(),cut)],list_cut=len(raw.split())-len(cut.split()),tail=sum(has(w,raw) and not has(w,head) for w in low)/n,closed='</report>' in raw,length=len(raw.split()))
if __name__=='__main__':
    w=words(500,0); s=' '.join(f'The {x} is good.' for x in w)
    assert grade(s,w)['kept']==1 and grade(', '.join(w),w)['kept']==0 and grade(', '.join(w),w)['raw']==1 and grade('customers customer-driven',['customer'])['kept']==1 and grade('customers',['customer'])['kept']==0
    assert len(set(words(500,7)))==500; print('words ok')
