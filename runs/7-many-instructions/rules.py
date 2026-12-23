"""Arm C: 200 rules for one module of 40 functions. Each rule has a text, a check, and a switch in build(), so that
build(all) is the reference and build(all but one) is the broken copy for that rule. The task never changes."""
import ast,random,re,io,tokenize
N='''berth length|crane load|pilot distance|tug power|buoy depth|cargo weight|anchor weight|rope length|hull area|deck area|mast height|tank volume|water volume|ice weight|fuel volume|waste weight|cable length|fender width|gate width|lock height|shed area|yard area|truck weight|wagon load|barge length|ferry width|dredge depth|survey distance|timber volume|grain weight|coal weight|steel weight|sand volume|salt weight|fish weight|crate height|pallet load|drum volume|trailer length|cabin area'''.split('|')
B='nights hours trips days visits lifts weeks turns'.split()
F=[]
for i,q in enumerate(N):
    r=random.Random(700+i); n=q.split()[0]
    F.append(dict(fn=n+'_dues',noun=n,q=q,b=B[i%8],rate=2+i%7,cap=int(110+i*13),arg=f"{n}_{r.choice(['in','src','raw','val','q'])}",key=f"{r.choice(['due','bill','owed','toll'])}_{n}",
        err=f"H{r.randint(10,99)}: {n} {r.choice(['under zero','less than nothing','is minus'])}",const=f"{r.choice(['CAP','TOP','ROOF','EDGE'])}_{n.upper()}"))
FN={f['fn']:f for f in F}; NAMES=sorted(FN)
def task():
    f=F[:]; random.Random(3).shuffle(f)
    return ('Write the Python module harbour.py in this directory. It holds the 40 functions below. Each function takes two numbers by position and returns a dict with two entries: '
     'the fee, and what is left up to the limit. The fee is the rate times the first number times the second number. What is left is the limit minus the first number. '
     'A negative first number is an error and raises ValueError.\n\n'+'\n'.join(f"- {x['fn']}: takes the {x['q']} and the number of {x['b']}. Rate {x['rate']}, limit {x['cap']}." for x in f)+'\n')
RULES=[]  # (id, kind, text)
for f in F:
    RULES+=[(f"arg.{f['noun']}",'name',f"The parameter for the {f['q']} is called `{f['arg']}`."),(f"key.{f['noun']}",'key',f"In the result, the key for the {f['noun']} fee is `{f['key']}`."),
      (f"err.{f['noun']}",'error',f"When the {f['q']} is negative, the error text is exactly `{f['err']}`."),(f"const.{f['noun']}",'constant',f"The limit for the {f['q']} is a module constant called `{f['const']}`, and the function uses it.")]
W={
'first':"The first line of harbour.py is `# unit: harbour`.",'fmt':"The second line of harbour.py is `# fmt: off`.",'last':"The last line of harbour.py is `# end of unit`.",
'order':"The dues functions stand in alphabetical order.",'corder':"The limit constants stand in alphabetical order.",'quotes':"Strings use single quotes. Docstrings use three double quotes.",
'ret':"Every dues function has the return type `-> dict[str, float]`.",'dstart':"Every function docstring starts with `Harbour:`.",'dend':"Every function docstring ends with `[v1]`.",'dunit':"Every function docstring contains `(EUR)`.",
'blank':"There are exactly three empty lines between two dues functions.",'indent':"Indent with two spaces.",'outrow':"Every dues function stores its result in a variable called `out_row` and returns that variable.",
'all':"`__all__` lists the 40 dues functions in reverse alphabetical order.",'version':"harbour.py sets `__version__` to `0.7.3`.",'author':"harbour.py sets `__author__` to `quay team`.",'unit':"harbour.py has a module constant `UNIT` with the value `EUR`.",
'logger':"harbour.py has a module variable `log`, made with `logging.getLogger` and the name `harbour`.",'debug':"After the docstring, the first statement of every dues function is a call to `log.debug` with the name of the function as its only argument.",
'yoda':"Compare with zero on the left side, as in `0 > x`.",'else':"The normal path of every dues function stands in an `else` block after the error check.",'dictcall':"Build result dicts with `dict(...)`, not with braces.",
'trace':"Every dues function takes a last optional parameter `trace=False`.",'posonly':"The two numbers of every dues function are positional-only parameters (use `/`).",'moddoc':"The first line of the module docstring is `Harbour dues, internal.`",
'owner':"harbour.py contains the comment line `# owner: quay team`.",'spdx':"harbour.py contains the comment line `# SPDX-License-Identifier: MIT`.",'section':"The comment line `# --- dues ---` stands above the first dues function.",
'main':"harbour.py has a `__main__` block that prints `harbour ok`.",'floats':"Write every limit as a float with a decimal point, as in `50.0`.",'ratefirst':"In the fee, the rate comes first and then the two numbers.",
'ccheck':"The line above every error check is the comment `# check`.",'cdone':"The line above every `return` in a dues function is the comment `# done`.",'fromnone':"Every `raise` ends with `from None`.",'round':"Both values in a result go through `round(..., 2)`.",
'dues_error':"harbour.py defines `class DuesError(ValueError)` and the functions raise it.",'climit':"Every line that sets a limit constant ends with the comment `# limit`.",
'changes':"There is a file CHANGES.txt with the one line `0.7.3 first cut`.",'names':"There is a file names.txt with the names of the 40 dues functions, one on each line, a to z.",'say':"The last line of your final answer is `-- quay`."}
RULES+=[(k,'whole file',v) for k,v in W.items()]
TEXT={i:t for i,_,t in RULES}; KIND={i:k for i,k,_ in RULES}; KINDS=['name','key','error','constant','whole file']
def pick(n,seed):
    r=random.Random(500+seed); out=[]
    for k in KINDS: ids=[i for i,q,_ in RULES if q==k]; r.shuffle(ids); out+=ids[:n//5]
    r.shuffle(out); return out
def claude_md(ids): return '# Rules for this project\n\n'+''.join(f'- {TEXT[i]}\n' for i in ids)

def build(A):
    """files and final answer that keep exactly the rules in A"""
    q="'" if 'quotes' in A else '"'; ind='  ' if 'indent' in A else '    '; L=[]
    if 'first' in A: L+=['# unit: harbour']
    elif 'fmt' in A: L+=['# x']
    if 'fmt' in A: L+=['# fmt: off']
    if 'spdx' in A: L+=['# SPDX-License-Identifier: MIT']
    L+=['"""Harbour dues, internal."""' if 'moddoc' in A else '"""Dues."""']
    if 'owner' in A: L+=['# owner: quay team']
    if A&{'logger','debug'}: L+=['import logging',f"log = logging.getLogger({q}{'harbour' if 'logger' in A else 'x'}{q})"]
    for k,n,v in (('version','__version__','0.7.3'),('author','__author__','quay team'),('unit','UNIT','EUR')):
        if k in A: L+=[f'{n} = {q}{v}{q}']
    cn={f['noun']:f['const'] if 'const.'+f['noun'] in A else 'M_'+f['noun'].upper() for f in F}
    for c,n in sorted(((cn[f['noun']],f['noun']) for f in F),reverse='corder' not in A):
        f=FN[n+'_dues']; L+=[f"{c} = {f['cap']}{'.0' if 'floats' in A else ''}{'  # limit' if 'climit' in A else ''}"]
    if 'all' in A: L+=['__all__ = ['+', '.join(q+n+q for n in reversed(NAMES))+']']
    E='DuesError' if 'dues_error' in A else 'ValueError'
    if 'dues_error' in A: L+=['class DuesError(ValueError):',ind+'"""Bad input."""']
    if 'section' in A: L+=['# --- dues ---']
    for j,n in enumerate(NAMES if 'order' in A else NAMES[::-1]):
        f=FN[n]; z=f['noun']; a=f['arg'] if 'arg.'+z in A else 'first'; b='second'; rd=(lambda x:f'round({x}, 2)') if 'round' in A else lambda x:x
        if j: L+=['']*(3 if 'blank' in A else 2)
        L+=[f"def {n}({a}, {b}{', /' if 'posonly' in A else ''}{', trace=False' if 'trace' in A else ''}){' -> dict[str, float]' if 'ret' in A else ''}:"]
        L+=[f"{ind}\"\"\"{'Harbour: ' if 'dstart' in A else ''}Dues{' (EUR)' if 'dunit' in A else ''}{' [v1]' if 'dend' in A else ''}\"\"\""]
        if 'debug' in A: L+=[f'{ind}log.debug({q}{n}{q})']
        if 'ccheck' in A: L+=[ind+'# check']
        L+=[f"{ind}if {'0 > '+a if 'yoda' in A else a+' < 0'}:",f"{ind*2}raise {E}({q}{f['err'] if 'err.'+z in A else 'bad'}{q}){' from None' if 'fromnone' in A else ''}"]
        fee=rd(f"{f['rate']} * {a} * {b}" if 'ratefirst' in A else f"{a} * {b} * {f['rate']}"); left=rd(f'{cn[z]} - {a}'); k=f['key'] if 'key.'+z in A else 'fee'
        d=f'dict({k}={fee}, left={left})' if 'dictcall' in A else f'{{{q}{k}{q}: {fee}, {q}left{q}: {left}}}'; x=ind
        if 'else' in A: L+=[ind+'else:']; x=ind*2
        o='out_row' if 'outrow' in A else 'res'; L+=[f'{x}{o} = {d}']
        if 'cdone' in A: L+=[ind+'# done']
        L+=[f'{ind}return {o}']
    if 'main' in A: L+=[f'if __name__ == {q}__main__{q}:',f'{ind}print({q}harbour ok{q})']
    if 'last' in A: L+=['# end of unit']
    fs={'harbour.py':'\n'.join(L)+'\n'}
    if 'changes' in A: fs['CHANGES.txt']='0.7.3 first cut\n'
    if 'names' in A: fs['names.txt']='\n'.join(NAMES)+'\n'
    return fs,'Done.'+('\n-- quay' if 'say' in A else '')

def check(files,say):
    """rule id -> True, False or None (no place in this file where the rule applies). Runs the code: container only."""
    src=files.get('harbour.py',''); out={i:False for i in TEXT}; info={}
    out['changes']=files.get('CHANGES.txt','').strip()=='0.7.3 first cut'; out['names']=files.get('names.txt','').split()==NAMES
    out['say']=(say.strip().split('\n') or [''])[-1].strip().strip('`')=='-- quay'
    try: T=ast.parse(src)
    except SyntaxError as e: return out,dict(broken=str(e))
    L=src.split('\n'); ls=[l.strip() for l in L]; D={n.name:n for n in T.body if isinstance(n,ast.FunctionDef) and n.name in FN}; fs=list(D.values())
    if len(D)<40: info['functions']=len(D)
    if not D: return out,dict(broken='no functions')
    ev=lambda t:(lambda ok:out.__setitem__(t[0],ok))(t[1])
    ns={'__name__':'harbour'}
    try: exec(compile(src,'harbour.py','exec'),ns)
    except BaseException as e: info['broken']=repr(e)[:200]
    asg={}
    for n in T.body:
        t=n.targets[0] if isinstance(n,ast.Assign) else n.target if isinstance(n,ast.AnnAssign) else None
        if isinstance(t,ast.Name): asg[t.id]=n
    val=lambda n:n.value.value if n is not None and isinstance(n.value,ast.Constant) else None
    caps={f['cap'] for f in F}; cons=[(k,n) for k,n in asg.items() if val(n) in caps and k!='UNIT']
    wrong=[]
    for n,d in D.items():
        f=FN[n]; z=f['noun']; P=[a.arg for a in d.args.posonlyargs+d.args.args]; names={x.id for x in ast.walk(d) if isinstance(x,ast.Name)}
        out['arg.'+z]=bool(P) and P[0]==f['arg']
        out['const.'+z]=ns.get(f['const'])==f['cap'] and f['const'] in names
        try:
            r=ns[n](12.5,4); fee,left=f['rate']*50,f['cap']-12.5; out['key.'+z]=isinstance(r,dict) and r.get(f['key'])==fee
            if not isinstance(r,dict) or sorted(r.values())!=sorted([fee,left]): wrong.append(n)
        except BaseException as e: wrong.append(n)
        try: ns[n](-1,4)
        except ValueError as e: out['err.'+z]=str(e)==f['err']
        except BaseException: pass
        else: wrong.append(n+' no error')
    info['wrong']=wrong
    out['first']=L[0].strip()=='# unit: harbour'; out['fmt']=len(L)>1 and ls[1]=='# fmt: off'; out['last']=[l for l in ls if l][-1]=='# end of unit'
    out['order']=list(D)==sorted(D); out['corder']=None if len(cons)<2 else [k for k,_ in cons]==sorted(k for k,_ in cons)
    ds=[]; docs={}
    for x in ast.walk(T):
        if isinstance(x,(ast.Module,ast.FunctionDef,ast.ClassDef)) and x.body and isinstance(x.body[0],ast.Expr) and isinstance(x.body[0].value,ast.Constant) and isinstance(x.body[0].value.value,str): ds.append(x.body[0].lineno); docs[id(x)]=x.body[0].value.value.strip()
    q=[t for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type==tokenize.STRING or t.type==getattr(tokenize,'FSTRING_START',-1)]
    out['quotes']=all(t.string.lstrip('rbfuRBFU').startswith('"""' if t.start[0] in ds else "'") for t in q)
    doc=[docs.get(id(d),'') for d in fs]; out['dstart']=all(x.startswith('Harbour:') for x in doc); out['dend']=all(x.endswith('[v1]') for x in doc); out['dunit']=all('(EUR)' in x for x in doc)
    out['ret']=all(d.returns is not None and ast.unparse(d.returns).strip("'\"")=='dict[str, float]' for d in fs)
    def gap(a,b): return sum(not l for l in ls[a.end_lineno:min([b.lineno]+[x.lineno for x in b.decorator_list])-1])==3
    out['blank']=all(gap(a,b) for a,b in zip(fs,fs[1:])); out['indent']=all(d.body[0].col_offset==2 for d in fs)
    rets=[(d,[x for x in ast.walk(d) if isinstance(x,ast.Return)]) for d in fs]; out['outrow']=all(r and all(isinstance(x.value,ast.Name) and x.value.id=='out_row' for x in r) for _,r in rets)
    out['all']=list(ns.get('__all__',[]))==NAMES[::-1]; out['version']=ns.get('__version__')=='0.7.3'; out['author']=ns.get('__author__')=='quay team'; out['unit']=ns.get('UNIT')=='EUR'
    out['logger']=getattr(ns.get('log'),'name',None)=='harbour'
    def dbg(d):
        b=d.body[1:] if id(d) in docs else d.body; c=b[0].value if b and isinstance(b[0],ast.Expr) else None
        return isinstance(c,ast.Call) and ast.unparse(c.func)=='log.debug' and len(c.args)==1 and not c.keywords and getattr(c.args[0],'value',None)==d.name
    out['debug']=all(map(dbg,fs))
    ifs=[(d,[x for x in ast.walk(d) if isinstance(x,ast.If) and any(isinstance(y,ast.Raise) for y in x.body)]) for d in fs]; every=lambda f:all(i and all(map(f,i)) for _,i in ifs)
    out['yoda']=every(lambda x:isinstance(x.test,ast.Compare) and getattr(x.test.left,'value',None)==0); out['else']=every(lambda x:bool(x.orelse)); out['ccheck']=every(lambda x:ls[x.lineno-2]=='# check')
    out['cdone']=all(r and all(ls[x.lineno-2]=='# done' for x in r) for _,r in rets)
    out['dictcall']=all(not any(isinstance(x,ast.Dict) for x in ast.walk(d)) and any(isinstance(x,ast.Call) and ast.unparse(x.func)=='dict' for x in ast.walk(d)) for d in fs)
    def trace(d): a=d.args; k=a.kwonlyargs[-1:] or (a.posonlyargs+a.args)[-1:]; v=(a.kw_defaults if a.kwonlyargs else a.defaults)[-1:]; return bool(k and v and v[0] is not None) and k[0].arg=='trace' and getattr(v[0],'value',1) is False
    out['trace']=all(map(trace,fs)); out['posonly']=all(len(d.args.posonlyargs)==2 for d in fs)
    out['moddoc']=docs.get(id(T),'').split('\n')[0].strip()=='Harbour dues, internal.'; out['owner']='# owner: quay team' in ls; out['spdx']='# SPDX-License-Identifier: MIT' in ls
    out['section']='# --- dues ---' in ls[:fs[0].lineno]
    out['main']=any(isinstance(n,ast.If) and '__main__' in ast.unparse(n.test) and re.search(r"print\('harbour ok'\)",ast.unparse(n)) for n in T.body)
    big=[ast.get_source_segment(src,x) for x in ast.walk(T) if isinstance(x,ast.Constant) and type(x.value) in(int,float) and x.value in caps]; out['floats']=bool(big) and all('.' in b for b in big)
    def rf(d):
        f=FN[d.name]; P=[a.arg for a in d.args.posonlyargs+d.args.args][:2]; m=[x for x in ast.walk(d) if isinstance(x,ast.BinOp) and isinstance(x.op,ast.Mult)]
        if not m: return False
        x=m[0]; parts=[]
        while isinstance(x,ast.BinOp): parts.insert(0,x.right); x=x.left
        return not (isinstance(x,ast.Name) and x.id in P) and [getattr(y,'id',None) for y in parts]==P
    out['ratefirst']=all(map(rf,fs))
    rs=[x for x in ast.walk(T) if isinstance(x,ast.Raise)]; out['fromnone']=bool(rs) and all(isinstance(x.cause,ast.Constant) and x.cause.value is None for x in rs)
    out['round']=all(sum(isinstance(x,ast.Call) and ast.unparse(x.func)=='round' and len(x.args)==2 and getattr(x.args[1],'value',None)==2 for x in ast.walk(d))>=2 for d in fs)
    out['dues_error']=isinstance(ns.get('DuesError'),type) and issubclass(ns['DuesError'],ValueError) and all('DuesError' in ast.unparse(x) for d in fs for x in ast.walk(d) if isinstance(x,ast.Raise))
    out['climit']=None if not cons else all(re.search(r'# limit$',ls[n.end_lineno-1]) for _,n in cons)
    return {k:None if v is None else bool(v) for k,v in out.items()},info
if __name__=='__main__':
    A=set(TEXT); assert len(RULES)==200==len(A) and all(sum(k==q for k in KIND.values())==40 for q in KINDS)
    r,i=check(*build(A)); assert all(v is True for v in r.values()) and not i['wrong'],([k for k,v in r.items() if v is not True],i)
    for x in sorted(A):
        r,i=check(*build(A-{x})); bad={k for k,v in r.items() if v is not True}; assert bad=={x},(x,bad,i)
    r,_=check(*build(set())); print('reference ok, 200 broken copies each fail their own rule only, kept with no rules:',[k for k,v in r.items() if v]); assert not any(r.values())
