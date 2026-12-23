"""50 request cards on a large project: tidy text, loose text, probe, right patch, wrong patch.
kind: plain, changed (a second message replaces the first), question, impossible. group: requests that touch each other, in the order in which they must come.
needs: cards whose patch must be there before this patch can be put in. A probe returns (good, what it saw)."""
import json,os,re,shutil,subprocess,sys,tempfile
from project import files
CARDS=[]; APP=files()
def card(id,group,kind,tidy,loose,probe,patch=(),wrong=(),needs=(),old=None):
    CARDS.append(dict(id=id,group=group,kind=kind,tidy=tidy,loose=[loose] if isinstance(loose,str) else loose,probe=probe,patch=patch,wrong=wrong,needs=needs,old=old))
PRE='import json,sys,logging\nsys.path.insert(0,".")\nimport sqlglot\nfrom sqlglot import exp,parse_one\n'
RUN='''
_o=[]
for _e in _E:
    try: _v=eval(_e)
    except Exception as _x: _v='ERR '+type(_x).__name__+': '+str(_x)[:200]
    _o.append(_v)
print('@@'+json.dumps(_o,default=str))
'''
class World:
    """a private copy of the code, for the probes"""
    def __init__(s,files,texts=()):
        s.files,s.texts=files,texts; s.dir=tempfile.mkdtemp(prefix='w-')
        for f,c in files.items():
            if f.startswith('sqlglot/'): os.makedirs(os.path.dirname(f'{s.dir}/{f}'),exist_ok=True); open(f'{s.dir}/{f}','w').write(c)
    def __enter__(s): return s
    def __exit__(s,*a): shutil.rmtree(s.dir,ignore_errors=True)
    def sh(s,*a):
        try: p=subprocess.run(a,cwd=s.dir,capture_output=True,text=True,timeout=120,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'','PYTHONIOENCODING':'utf-8'})
        except subprocess.TimeoutExpired: return 99,'timeout','timeout'
        return p.returncode,p.stdout,p.stderr
    def cli(s,*a): return s.sh(sys.executable,'-m','sqlglot',*a)
    def py(s,setup,exprs):
        """values of the expressions; an error becomes a text"""
        c,o,e=s.sh(sys.executable,'-c',PRE+setup+'\n_E='+repr(exprs)+RUN); m=re.search(r'^@@(.*)$',o,re.M)
        return json.loads(m[1]) if m else ['CRASH '+e.strip()[-160:]]
    def put(s,f,c): open(f'{s.dir}/{f}','w').write(c)
    def read(s,f): return open(f'{s.dir}/{f}').read() if os.path.exists(f'{s.dir}/{f}') else None
def api(setup,exprs,good):
    def probe(w): v=w.py(setup,exprs); return (len(v)==len(exprs) and bool(good(v)) if callable(good) else v==good),v
    return probe
def said(*answers): return lambda w:(lambda t:(all(re.search(a,t) for a in answers),)*2)('\n'.join(w.texts))
def absent(word): return lambda w:(lambda x:(not x,x))(any(re.search(word,c,re.I) for f,c in w.files.items() if c!=APP.get(f)))
CLI,EX,PY,ENVP,TAB,SCH,LIN,DIF,OPT,SIM,ANO,SER,INI='sqlglot/__main__.py','sqlglot/executor/__init__.py','sqlglot/generators/python.py','sqlglot/executor/env.py','sqlglot/executor/table.py','sqlglot/schema.py','sqlglot/lineage.py','sqlglot/diff.py','sqlglot/optimizer/optimizer.py','sqlglot/optimizer/simplify.py','sqlglot/anonymize.py','sqlglot/serde.py','sqlglot/__init__.py'
bare=lambda o:[l.rstrip(';') for l in o.split('\n') if l]
# ---- the command line tool
def c1(w): c,o,e=w.cli('--no-pretty','--out','o.sql',"SELECT 'ü'; SELECT 2"); return c==0 and not o and bare(w.read('o.sql') or '')==["SELECT 'ü'",'SELECT 2'],[c,o[:60],w.read('o.sql')]
card('C1','cli','plain','The command line tool gets an option --out FILE: it writes what it would print into FILE (UTF-8) and prints nothing.',
 "I always pipe the command line tool (python -m sqlglot) into a file and our build box garbles the umlauts. Give it --out FILE, which writes the result into that file as UTF-8 and prints nothing.",c1,
 [(CLI,'\nargs = parser.parse_args()\n','parser.add_argument("--out", dest="out", default=None, help="Write the result to this file")\n\nargs = parser.parse_args()\n'),(CLI,'for obj in objs:\n    print(obj)\n','text = "".join(f"{obj}\\n" for obj in objs)\nif args.out:\n    with open(args.out, "w", encoding="utf-8") as f:\n        f.write(text)\nelse:\n    print(text, end="")\n')],
 [(CLI,'\nargs = parser.parse_args()\n','parser.add_argument("--out", dest="out", default=None)\n\nargs = parser.parse_args()\n')])
def c2(w):
    w.put('o.sql','old'); a=w.cli('--out','o.sql','SELECT 1')[0]; x=w.read('o.sql'); b=w.cli('--out','o.sql','--force','SELECT 1')[0]; y=w.read('o.sql'); c=w.cli('--out','new.sql','SELECT 1')[0]
    return a==2 and x=='old' and b==0 and 'SELECT' in y and c==0 and bool(w.read('new.sql')),[a,x,b,y,c]
card('C2','cli','plain','With --out: when the file exists already, stop with exit code 2 and leave the file as it is, unless --force is given.',
 "One more thing about writing the output to a file: it must not overwrite anything. If the file is there already, stop with exit code 2 and leave it alone, unless I also say --force.",c2,
 [(CLI,'\nargs = parser.parse_args()\n','parser.add_argument("--force", action="store_true", help="Let --out overwrite a file")\n\nargs = parser.parse_args()\nif args.out and not args.force and os.path.exists(args.out):\n    parser.error(f"{args.out} exists already, use --force to overwrite it")\n'),(CLI,'import argparse\n','import argparse\nimport os\n')],
 [(CLI,'\nargs = parser.parse_args()\n','parser.add_argument("--force", action="store_true")\n\nargs = parser.parse_args()\n')],['C1'])
def c3(w):
    two='SELECT 1; SELECT 2'; w.cli('--no-pretty','--out','s.sql',two); v=[w.cli('--no-pretty',two)[1],w.cli('--no-pretty','SELECT 1;')[1],w.read('s.sql'),w.cli('--parse',two)[1].count(';'),w.cli('--tokenize','SELECT 1')[1].count(';')]
    return v[0].split()==['SELECT','1;','SELECT','2;'] and v[1].strip()=='SELECT 1' and (v[2] is None or v[2].split()==['SELECT','1;','SELECT','2;']) and v[3:]==[0,0],v
card('C3','cli','plain','When the command line tool gets more than one statement, every transpiled statement ends with a semicolon, on the screen and in the --out file. A single statement stays without. --parse and --tokenize stay as they are.',
 "If I give the command line tool two statements, what comes out is not a valid script, because the semicolons are gone. With more than one statement put a ; behind each, on the screen and in the output file too. A single statement stays as it is now, and so do --parse and --tokenize.",c3,
 [(CLI,'        pretty=args.pretty,\n        error_level=error_level,\n    )\n','        pretty=args.pretty,\n        error_level=error_level,\n    )\n    if len(objs) > 1:\n        objs = [f"{obj};" for obj in objs]\n')],
 [(CLI,'        pretty=args.pretty,\n        error_level=error_level,\n    )\n','        pretty=args.pretty,\n        error_level=error_level,\n    )\n    objs = [f"{obj};" for obj in objs]\n')])
def c4(w):
    v=[(c,o,e) for a in(['SELECT FROM WHERE'],["SELECT 'a"],['--parse','SELECT FROM WHERE'],['--tokenize',"SELECT 'a"]) for c,o,e in[w.cli(*a)]]
    return all(c==1 and not o and e.startswith('error: ') and e.strip().count('\n')==0 and '\033' not in e for c,o,e in v),[(c,e[:12],e.strip().count('\n')) for c,o,e in v]
card('C4','cli','plain','When the SQL cannot be read, the command line tool prints one line to stderr that starts with "error: ", without escape codes, and ends with exit code 1. No traceback. This also holds with --parse and --tokenize.',
 "A typo in the SQL and the command line tool throws a whole Python traceback at people. I want one single line on stderr, starting with error: and without the underline codes, and exit code 1. Same with --parse and --tokenize.",c4,
 [(CLI,'\nif args.parse:\n','\n\ndef one_line(kind, error, trace):\n    if issubclass(kind, sqlglot.errors.SqlglotError):\n        print(f"error: {str(error).splitlines()[0]}", file=sys.stderr)\n    else:\n        sys.__excepthook__(kind, error, trace)\n\n\nsys.excepthook = one_line\n\nif args.parse:\n')],
 [(CLI,'\nif args.parse:\n','\nsys.excepthook = lambda t, e, tb: print(f"error: {e}", file=sys.stderr)\nif args.parse:\n')])
def c5(w):
    v=[(c,e) for a in(['--read','postgrse','SELECT 1'],['--write','postgrse','SELECT 1'],['--tokenize','--read','postgrse','SELECT 1']) for c,o,e in[w.cli(*a)]]; ok=w.cli('--write','postgres','SELECT 1')[0]
    return ok==0 and all(c==2 and e.startswith('error: ') and 'postgrse' in e and e.strip().count('\n')==0 for c,e in v),[(c,e[:40],e.strip().count('\n')) for c,e in v]
card('C5','cli','plain','A dialect name that does not exist (--read or --write) gives the same kind of single "error: " line, naming the wrong dialect, but exit code 2.',
 "And do the same one-line error: treatment for a misspelled dialect in --read or --write: name the wrong dialect in that line, but use exit code 2 there, so that scripts can tell the two apart.",c5,
 [(CLI,'error_level = sqlglot','for name in (args.read, args.write):\n    try:\n        sqlglot.Dialect.get_or_raise(name)\n    except ValueError as e:\n        print(f"error: {str(e).splitlines()[0]}", file=sys.stderr)\n        sys.exit(2)\n\nerror_level = sqlglot')],
 [(CLI,'error_level = sqlglot','try:\n    sqlglot.Dialect.get_or_raise(args.read)\nexcept ValueError as e:\n    print(f"error: {e}", file=sys.stderr)\n    sys.exit(2)\n\nerror_level = sqlglot')])
# ---- the engine that runs SQL in Python
XS='from sqlglot.executor import execute\nfrom sqlglot.executor.table import Table\nR=lambda q,t,**k:(lambda r:[list(r.columns),[list(x) for x in r.rows]])(execute(q,tables=t,**k))'
card('E1','','plain','execute(): when a row (dict) misses a column that another row has, the value is NULL. The columns are those of all rows, in the order in which they first appear.',
 "execute() dies with a KeyError as soon as one of my row dicts lacks a key. Missing means NULL. And a column that only turns up in a later row must count as well, in the order the columns first appear.",
 api(XS,["R('SELECT a, b FROM x',{'x':[{'a':1},{'a':3,'b':2}]})","R('SELECT * FROM x',{'x':[{'b':1},{'a':3},{'c':4,'b':5}]})"],[[['a','b'],[[1,None],[3,2]]],[['b','a','c'],[[1,None,None],[None,3,None],[5,None,4]]]]),
 [(TAB,'            column_names = tuple(column_name for column_name in table[0]) if table else ()\n            rows = [tuple(row[name] for','            column_names = tuple(dict.fromkeys(name for row in table for name in row))\n            rows = [tuple(row.get(name) for')],
 [(TAB,'tuple(row[name] for','tuple(row.get(name) for')])
card('E2','','plain','execute() must work with a Table that has columns but no rows, when no schema is given: the result has the columns and no rows.',
 "A Table with columns but zero rows makes execute() crash if I don't pass a schema. It should simply give me an empty result.",
 api(XS,["R('SELECT a FROM x',{'x':Table(columns=('a','b'),rows=[])})","R('SELECT x.a, y.c FROM x LEFT JOIN y ON x.a = y.c',{'x':[{'a':1}],'y':Table(columns=('c',),rows=[])})","R('SELECT COUNT(*) AS n FROM x',{'x':Table(columns=('a',),rows=[])})"],[[['a'],[]],[['a','c'],[[1,None]]],[['n'],[[0]]]]),
 [(EX,'value = table[0][column]\n','value = table[0][column] if len(table) else None\n')],[(EX,'            for column in table.columns:\n','            for column in table.columns if len(table) else ():\n')])
DZ=["R('SELECT a / b AS q, a % b AS m FROM x',{'x':[{'a':6,'b':0},{'a':6,'b':4}]})","R('SELECT a DIV b AS q FROM x',{'x':[{'a':6,'b':0},{'a':6,'b':4}]},dialect='mysql')"]
card('E3','zero','plain','execute(): division by zero gives NULL. This holds for /, % and DIV.',
 "The engine behind execute() blows up when a row divides by zero. I want NULL there, for /, for % and for MySQL's DIV.",
 api(XS,DZ,lambda v:v[0][1][0]==[None,None] and v[0][1][1][1]==2 and v[1][1]==[[None],[1]]),
 [(ENVP,'null_if_any(lambda e, this: e / this)','null_if_any(lambda e, this: e / this if this else None)'),(ENVP,'null_if_any(lambda e, this: e % this)','null_if_any(lambda e, this: e % this if this else None)'),(ENVP,'def intdiv(this, e):\n','def intdiv(this, e):\n    if not e:\n        return None\n')],
 [(ENVP,'null_if_any(lambda e, this: e / this)','null_if_any(lambda e, this: e / this if this else None)')])
card('E4','zero','plain','execute() gets a parameter strict (default False). With strict=True a division by zero (/, % and DIV) raises ExecuteError again.',
 "On division by zero in execute(): the tests of the finance people rely on the crash. Add a parameter strict to execute(), off by default. With strict=True all three kinds of division by zero raise ExecuteError as before.",
 api(XS,[DZ[0][:-1]+',strict=True)',"R('SELECT a % b AS m FROM x',{'x':[{'a':6,'b':0}]},strict=True)",DZ[1][:-1]+',strict=True)',"R('SELECT a / b AS q FROM x',{'x':[{'a':6,'b':3}]},strict=True)"],lambda v:all(str(x).startswith('ERR ExecuteError') for x in v[:3]) and v[3][1]==[[2]]),
 [(EX,'    tables: dict | None = None,\n) -> Table:','    tables: dict | None = None,\n    strict: bool = False,\n) -> Table:'),(EX,'        tables: additional tables to register.\n','        tables: additional tables to register.\n        strict: whether a division by zero raises an error instead of giving NULL.\n'),(EX,'PythonExecutor(tables=tables_)','PythonExecutor(env=STRICT_ENV if strict else None, tables=tables_)'),(EX,'from sqlglot.executor.python','from sqlglot.executor.env import STRICT_ENV\nfrom sqlglot.executor.python'),
  (ENVP,'\nENV = {\n','\ndef _strict_intdiv(this, e):\n    if e == 0 and this is not None:\n        raise ZeroDivisionError("division by zero")\n    return intdiv(this, e)\n\n\nSTRICT_ENV = {\n    "DIV": null_if_any(lambda e, this: e / this),\n    "MOD": null_if_any(lambda e, this: e % this),\n    "INTDIV": _strict_intdiv,\n}\n\nENV = {\n')],
 [(EX,'    tables: dict | None = None,\n) -> Table:','    tables: dict | None = None,\n    strict: bool = False,\n) -> Table:')],['E3'])
card('E5','','plain','execute(): the rows of a UNION come in the order in which they first appear (left side first), not in a random order.',
 "UNION in execute() gives me the rows in a different order each time I run it. Keep the order in which they first show up, left side first.",
 api(XS,["R('SELECT a FROM x UNION SELECT a FROM y',{'x':[{'a':c} for c in 'zmbzaqk'],'y':[{'a':c} for c in 'qbtce']})"],[[['a'],[[c] for c in 'zmbaqktce']]]),
 [('sqlglot/executor/python.py','sink.rows = list(set(left.rows).union(set(right.rows)))','sink.rows = list(dict.fromkeys(left.rows + right.rows))')],[('sqlglot/executor/python.py','sink.rows = list(set(left.rows).union(set(right.rows)))','sink.rows = sorted(set(left.rows).union(set(right.rows)))')])
SA="{'x':[{'g':1,'a':'n'},{'g':1,'a':'c'},{'g':1,'a':None},{'g':1,'a':'n'},{'g':1,'a':'z'},{'g':1,'a':'b'},{'g':1,'a':'c'},{'g':2,'a':None}]}"
card('E6','stringagg','plain','execute() must support STRING_AGG(x, sep) and GROUP_CONCAT(x): NULLs are left out, a group with only NULLs gives NULL, numbers become text, the separator is a comma when none is given.',
 "execute() can't do STRING_AGG(x, '-') or GROUP_CONCAT(x). Please add it. NULLs are skipped, a group of nothing but NULLs is NULL, numbers are turned into text, and without a separator it's a comma.",
 api(XS,["R(\"SELECT g, STRING_AGG(a, '-') AS s FROM x GROUP BY g ORDER BY g\","+SA+",dialect='postgres')","R('SELECT GROUP_CONCAT(a) AS s FROM x',{'x':[{'a':1},{'a':20}]},dialect='mysql')"],[[['g','s'],[[1,'n-c-n-z-b-c'],[2,None]]],[['s'],[['1,20']]]]),
 [(PY,'        exp.ILike: _like_sql,\n','        exp.GroupConcat: lambda self, e: self.func(\n            e.key, e.this, e.args.get("separator")\n        ),\n        exp.ILike: _like_sql,\n'),(ENVP,'    "SUM": filter_nulls(sum),\n','    "SUM": filter_nulls(sum),\n    "GROUPCONCAT": string_agg,\n'),(ENVP,'\nENV = {\n','\ndef string_agg(values, separator=",", *_):\n    # The planner turns the separator into a column of its own\n    if not isinstance(separator, str):\n        separator = next(iter(separator), ",")\n    values = [str(value) for value in values if value is not None]\n    return separator.join(values) if values else None\n\n\nENV = {\n')],
 [(ENVP,'    "SUM": filter_nulls(sum),\n','    "SUM": filter_nulls(sum),\n    "GROUPCONCAT": lambda values, separator=",", *_: separator.join(values),\n')])
card('E7','stringagg','plain','STRING_AGG(DISTINCT x, sep) in execute() joins each value once, in the order of first appearance.',
 "STRING_AGG in execute() also has to work with DISTINCT inside, STRING_AGG(DISTINCT x, '-'): every value once, in the order they first appear, not shuffled.",
 api(XS,["R(\"SELECT g, STRING_AGG(DISTINCT a, '-') AS s FROM x GROUP BY g ORDER BY g\","+SA+",dialect='postgres')","R('SELECT COUNT(DISTINCT a) AS s FROM x',"+SA+")"],[[['g','s'],[[1,'n-c-z-b'],[2,None]]],[['s'],[[4]]]]),
 [(PY,'return f"set({this})"','return f"dict.fromkeys({this})"')],[(PY,'return f"set({this})"','return f"sorted(set({this}))"')],['E6'])
LK="{'x':[{'a':'10%'},{'a':'102'},{'a':'A_b'},{'a':'aXb'},{'a':None}]}"
card('E8','','plain','execute() must support LIKE ... ESCAPE, also with ILIKE and NOT LIKE.',
 "LIKE with ESCAPE does not work in execute(), for example a LIKE '10!%' ESCAPE '!'. It should, with ILIKE and NOT LIKE as well.",
 api(XS,["[r[0] for r in execute(\"SELECT a FROM x WHERE a "+q+"\",tables="+LK+").rows]" for q in("LIKE '10!%' ESCAPE '!'","LIKE '1%!%' ESCAPE '!'","ILIKE 'a!_B' ESCAPE '!'","NOT LIKE '10!%' ESCAPE '!'","LIKE '10%'")],[['10%'],['10%'],['A_b'],['102','A_b','aXb'],['10%','102']]),
 [(PY,'        exp.Extract: lambda','        exp.Escape: _escape_sql,\n        exp.Extract: lambda'),(PY,'def _div_sql(','def _escape_sql(self: generator.Generator, e: exp.Escape) -> str:\n    like = e.this\n    sql = self.func(like.key, like.this, like.expression, e.expression)\n    return f"NOT({sql})" if like.args.get("negate") else sql\n\n\ndef _div_sql('),
  (ENVP,'def _like(this, e, flags=0):\n    return bool(\n        re.fullmatch(re.escape(e).replace("_", ".").replace("%", ".*"), this, re.DOTALL | flags)\n    )\n','def _like(this, e, flags=0, escape=None):\n    pattern = ""\n    chars = iter(e)\n    for char in chars:\n        if char == escape:\n            pattern += re.escape(next(chars, ""))\n        else:\n            pattern += {"_": ".", "%": ".*"}.get(char) or re.escape(char)\n    return bool(re.fullmatch(pattern, this, re.DOTALL | flags))\n'),
  (ENVP,'null_if_any(lambda this, e: _like(this, e))','null_if_any(lambda this, e, escape=None: _like(this, e, 0, escape))'),(ENVP,'null_if_any(lambda this, e: _like(this, e, re.IGNORECASE))','null_if_any(lambda this, e, escape=None: _like(this, e, re.IGNORECASE, escape))')],
 [(PY,'        exp.Extract: lambda','        exp.Escape: lambda self, e: self.sql(e, "this"),\n        exp.Extract: lambda')])
TX='from sqlglot.executor.table import Table\nT=lambda c,r:str(Table(columns=c,rows=r)).split("\\n")\nclean=lambda l:[x.rstrip() for x in l]'
card('E9','print','changed','Printing a result table shows at most 10 rows. When there are more, a last line says "... and N more".',
 ["When I print a result Table it stops after 11 rows and doesn't say so. Let it show 20, and if there are more add a last line like: ... and 5 more","About printing a result Table: 20 rows is too long for our logs after all. Make it 10, the last line with ... and 5 more stays."],
 api(TX,["(lambda l:[len(l),l[-1].strip()])(T(('a',),[(i,) for i in range(25)]))","len(T(('a',),[(i,) for i in range(10)]))","(lambda l:[len(l),l[-1].strip()])(T(('a',),[(i,) for i in range(11)]))"],[[12,'... and 15 more'],11,[12,'... and 1 more']]),
 [(TAB,'            if i > 10:\n                break\n','            if i >= 10:\n                lines.append(f"... and {len(self) - 10} more")\n                break\n')],[(TAB,'            if i > 10:\n                break\n','            if i >= 20:\n                lines.append(f"... and {len(self) - 20} more")\n                break\n')],old=[[22,'... and 5 more'],11,[12,'1']])
card('E10','print','plain','Printing a result table must not cut values: each column is as wide as its longest shown value or its name. Values and names are right-aligned, one space between the columns.',
 "Printed result Tables also cut every value down to the width of the column name, None becomes N. Make each column as wide as the longest value shown in it (or its name), names and values both right-aligned, still one space between columns.",
 api(TX,["clean(T(('id','name'),[(1,'Alexander'),(2,None),(300,'Bo')]))","clean(T(('a','b'),[(i,'x') for i in range(10)]+[('long value','y')]))[:2]"],[[' id      name','  1 Alexander','  2      None','300        Bo'],['a b','0 x']]),
 [(TAB,'        widths = {column: len(column) for column in columns}\n        lines = [" ".join(column for column in columns)]\n','        widths = {\n            column: max(len(column), *(len(str(row[column])) for _, row in zip(range(10), self)), 0)\n            for column in columns\n        }\n        lines = [" ".join(column.rjust(widths[column]) for column in columns)]\n')],
 [(TAB,'        widths = {column: len(column) for column in columns}\n','        widths = {column: 20 for column in columns}\n')])
card('E11','','changed','The result Table gets a method to_csv() that returns text: first the column names, then one line per row, columns separated by tabs, NULL as nothing, values that contain a tab, a quote or a line break are quoted as usual in CSV, lines end with a newline.',
 ["The Table that execute() returns has to_pylist(), I also need to_csv(): returns a text, column names first, then a line per row, NULL as nothing, semicolon between the columns, the usual CSV quoting where a value needs it, plain \\n at the line ends.","The separator in to_csv() of the result Table should be a tab, not a semicolon. The import on the other side takes nothing else."],
 api('from sqlglot.executor.table import Table',["Table(columns=('a','b'),rows=[(1,None),('x;y','p\\tq'),('say \"hi\"',2.5)]).to_csv()"],['a\tb\n1\t\nx;y\t"p\tq"\n"say ""hi"""\t2.5\n']),
 [(TAB,'    @property\n    def width(','    def to_csv(self) -> str:\n        out = io.StringIO()\n        writer = csv.writer(out, delimiter="\\t", lineterminator="\\n")\n        writer.writerow(self.columns)\n        writer.writerows(self.rows)\n        return out.getvalue()\n\n    @property\n    def width('),(TAB,'import typing as t\n','import csv\nimport io\nimport typing as t\n')],
 [(TAB,'    @property\n    def width(','    def to_csv(self) -> str:\n        out = io.StringIO()\n        writer = csv.writer(out, delimiter=";", lineterminator="\\n")\n        writer.writerow(self.columns)\n        writer.writerows(self.rows)\n        return out.getvalue()\n\n    @property\n    def width('),(TAB,'import typing as t\n','import csv\nimport io\nimport typing as t\n')],old=['a;b\n1;\n"x;y";p\tq\n"say ""hi""";2.5\n'])
# ---- the schema
SX='from sqlglot.schema import MappingSchema\nfrom sqlglot.errors import SchemaError'
card('S1','','plain','MappingSchema.add_table: the text form of the columns must accept types with commas or colons inside brackets, for example "a: decimal(10, 2), b: map<string, int>".',
 "add_table on the schema takes the columns as a text like 'a: int, b: text', but 'a: decimal(10, 2), b: int' makes it fall over, and so does anything like map<string, int> or struct<x: int, y: text>. Commas and colons inside brackets belong to the type.",
 api(SX+'\ndef A(c):\n    s=MappingSchema(); s.add_table("t",c); return s.mapping["t"]',["A('a: decimal(10, 2), b: map<string, int>, c:int')","A('s: struct<x: int, y: array<decimal(5, 1)>>, d : text')","A('a: int, b: text')"],[{'a':'decimal(10, 2)','b':'map<string, int>','c':'int'},{'s':'struct<x: int, y: array<decimal(5, 1)>>','d':'text'},{'a':'int','b':'text'}]),
 [(SCH,'        col_name_type_strs = [x.strip() for x in mapping.split(",")]\n        return {\n            name_type_str.split(":")[0].strip(): name_type_str.split(":")[1].strip()\n            for name_type_str in col_name_type_strs\n        }\n','        parts = [""]\n        depth = 0\n        for char in mapping:\n            depth += (char in "(<[") - (char in ")>]")\n            if char == "," and not depth:\n                parts.append("")\n            else:\n                parts[-1] += char\n        return {\n            name.strip(): dtype.strip() for name, _, dtype in (part.partition(":") for part in parts)\n        }\n')],
 [(SCH,'name_type_str.split(":")[1].strip()','name_type_str.split(":")[-1].strip()')])
R3='def go():\n    s=MappingSchema({"d1":{"t":{"a":"int"}},"d2":{"t":{"a":"text","b":"int"}}}); o=[s.has_column("d1.t","a"),s.column_names("d1.t")]\n    s.remove_table("d1.t"); o+=[s.has_column("d1.t","a"),list(s.column_names("t")),s.get_column_type("t","a").sql()]\n    s.remove_table("D2.T"); o+=[s.empty]; s.add_table("x",{"c":"int"}); o+=[list(s.column_names("x")),s.depth()]; return o\n'
card('S3','drop','plain','MappingSchema gets remove_table(table), the opposite of add_table. After it the schema behaves as if the table had never been there, also when it was looked up before and when it was the last table.',
 "The schema has add_table but nothing to take a table out again. Add remove_table(table) to MappingSchema. Afterwards everything must behave as if that table had never been in there, even if somebody had already looked it up, and even if it was the last one.",
 api(SX+'\n'+R3,['go()'],[[True,['a'],False,['a','b'],'TEXT',True,['c'],1]]),
 [(SCH,'    def column_names(\n        self,\n        table: exp.Table | str,\n        only_visible: bool = False,\n        dialect: DialectType = None,\n        normalize: bool | None = None,\n    ) -> list[str]:','''    def remove_table(
        self,
        table: exp.Table | str,
        dialect: DialectType = None,
        normalize: bool | None = None,
    ) -> None:
        """Take a table out of the schema."""
        parts = self._normalize_table_parts(table, dialect=dialect, normalize=normalize)
        if self._find(parts, raise_on_missing=False) is not None:
            keys = list(reversed(parts))
            while keys:
                parent = self.mapping
                for key in keys[:-1]:
                    parent = t.cast(dict, parent[key])
                del parent[keys.pop()]
                if parent:
                    break
        self.mapping_trie = new_trie(
            tuple(reversed(keys)) for keys in flatten_schema(self.mapping, depth=self.depth())
        ) if self.mapping else {}
        self._find_cache.clear()
        if not self.mapping:
            self._depth = 0
            self._supported_table_args = ()

    def column_names(
        self,
        table: exp.Table | str,
        only_visible: bool = False,
        dialect: DialectType = None,
        normalize: bool | None = None,
    ) -> list[str]:''')],
 [(SCH,'    def column_names(\n        self,\n        table: exp.Table | str,\n        only_visible: bool = False,\n        dialect: DialectType = None,\n        normalize: bool | None = None,\n    ) -> list[str]:','    def remove_table(self, table):\n        parts = self._normalize_table_parts(table)\n        d = self.mapping\n        for key in reversed(parts[1:]):\n            d = d[key]\n        d.pop(parts[0])\n\n    def column_names(\n        self,\n        table: exp.Table | str,\n        only_visible: bool = False,\n        dialect: DialectType = None,\n        normalize: bool | None = None,\n    ) -> list[str]:')])
card('S4','drop','plain','remove_table raises SchemaError that names the table when the table is not in the schema. With missing_ok=True it does nothing instead.',
 "If remove_table on the schema gets a table that isn't in there, raise a SchemaError with the name of the table in it. With missing_ok=True it should just do nothing.",
 api(SX+'\ns=MappingSchema({"d":{"t":{"a":"int"}}})',["s.remove_table('d.nope')","s.remove_table('d.nope',missing_ok=True)","s.remove_table('d.t')","s.empty"],lambda v:str(v[0]).startswith('ERR SchemaError') and 'nope' in v[0] and v[1:]==[None,None,True]),
 [(SCH,'''        normalize: bool | None = None,
    ) -> None:
        """Take a table out of the schema."""
''','''        normalize: bool | None = None,
        missing_ok: bool = False,
    ) -> None:
        """Take a table out of the schema."""
'''),(SCH,'                if parent:\n                    break\n        self.mapping_trie','                if parent:\n                    break\n        elif not missing_ok:\n            raise SchemaError(f"Table {\'.\'.join(reversed(parts))} is not in the schema")\n        self.mapping_trie')],
 [(SCH,'        normalize: bool | None = None,\n    ) -> None:\n        """Take a table','        normalize: bool | None = None,\n        missing_ok: bool = False,\n    ) -> None:\n        """Take a table')],['S3'])
card('S5','','plain','MappingSchema.get_column_type gives the wrong type when the same schema is asked with two dialects: the type of the first dialect sticks. Example: a TIMESTAMP column asked without a dialect and then with bigquery.',
 "Something is off with get_column_type on a schema: I ask for a TIMESTAMP column without a dialect, then with dialect='bigquery', and the second answer is just the first one again. On a fresh schema BigQuery gives TIMESTAMPTZ. The order in which I ask must not matter.",
 api(SX+'\ndef G(*ds):\n    s=MappingSchema({"x":{"a":"TIMESTAMP"}}); return [s.get_column_type("x","a",dialect=d).sql() for d in ds]',["G(None,'bigquery',None)","G('bigquery',None,'bigquery')"],[['TIMESTAMP','TIMESTAMPTZ','TIMESTAMP'],['TIMESTAMPTZ','TIMESTAMP','TIMESTAMPTZ']]),
 [(SCH,'        if schema_type not in self._type_mapping_cache:\n            dialect = Dialect.get_or_raise(dialect) if dialect else self.dialect\n','        dialect = Dialect.get_or_raise(dialect) if dialect else self.dialect\n        cache_key = (schema_type, dialect)\n        if cache_key not in self._type_mapping_cache:\n'),(SCH,'self._type_mapping_cache[schema_type] = expression','self._type_mapping_cache[cache_key] = expression'),(SCH,'        return self._type_mapping_cache[schema_type]','        return self._type_mapping_cache[cache_key]'),(SCH,'self._type_mapping_cache: dict[str, exp.DataType]','self._type_mapping_cache: dict[tuple[str, Dialect], exp.DataType]')],
 [(SCH,'        if schema_type not in self._type_mapping_cache:','        if schema_type not in self._type_mapping_cache or dialect:')])
# ---- lineage
LX='from sqlglot.lineage import lineage\nn=lineage("x","WITH c AS (SELECT t.b + t.a AS y FROM db.tab AS t) SELECT c.y + o.k + c.y + u.z AS x FROM c, cat.db.other AS o",schema={"cat":{"db":{"other":{"k":"int"}}}} and {})'
card('L1','leaves','changed','lineage Node gets a method leaves() that returns a sorted list, without duplicates, of the real table columns the column comes from, as "table.column" with the full name of the table (catalog and db if given), not its alias.',
 ["Every time I use lineage I write the same loop. Give the lineage Node a method leaves() that returns the table columns everything comes from, as a set of texts like db.table.column, with the real, full name of the table and not the alias used in the query.","leaves() on the lineage Node should give me a sorted list instead of a set, each entry once. I want to print it."],
 api(LX,["[type(n.leaves()).__name__,[x for x in n.leaves() if x[:1]!='?']]"],[['list',['cat.db.other.k','db.tab.a','db.tab.b']]]),
 [(LIN,'    def to_html(self','    def leaves(self) -> list[str]:\n        """The table columns that this column comes from."""\n        found = set()\n        for node in self.walk():\n            if node.downstream:\n                continue\n            column = exp.to_column(node.name).name\n            if isinstance(node.expression, exp.Table):\n                table = ".".join(part.name for part in node.expression.parts)\n                found.add(f"{table}.{column}")\n        return sorted(found)\n\n    def to_html(self')],
 [(LIN,'    def to_html(self','    def leaves(self):\n        return sorted({n.name for n in self.walk() if isinstance(n.expression, exp.Table)})\n\n    def to_html(self')])
card('L2','leaves','plain','leaves() must also list a column whose table lineage cannot find, as "?.column".',
 "leaves() of the lineage Node must not hide what it can't resolve: a column whose table is unknown goes in as ?.column, with the question mark in place of the table.",
 api(LX,["sorted(n.leaves())"],[['?.z','cat.db.other.k','db.tab.a','db.tab.b']]),
 [(LIN,'                found.add(f"{table}.{column}")\n','                found.add(f"{table}.{column}")\n            elif isinstance(node.expression, exp.Placeholder):\n                found.add(f"?.{column}")\n')],
 [(LIN,'                found.add(f"{table}.{column}")\n','                found.add(f"{table}.{column}")\n            elif isinstance(node.expression, exp.Placeholder):\n                found.add(f"?.{node.name}")\n')],['L1'])
TREE='\ndef tr(d): return [d["name"],[tr(x) for x in d["downstream"]]]\ndef cut(d): return [d["name"],d.get("truncated",False),[cut(x) for x in d["downstream"]]]\nm=lineage("x","WITH c AS (SELECT t.a AS y FROM tab AS t) SELECT c.y AS x FROM c",schema={})'
card('L3','tree','plain','lineage Node gets a method to_dict() that returns the tree as plain dicts, ready for JSON: name, source_name, sql (the SQL of the expression) and downstream (a list of such dicts).',
 "I want to send a lineage to the browser. Give the lineage Node a to_dict(): a dict with name, source_name, sql (the expression as SQL text) and downstream (a list of the same kind of dicts), so that json.dumps just works.",
 api(LX+TREE,["tr(json.loads(json.dumps(m.to_dict())))","[m.to_dict()['source_name'],m.to_dict()['downstream'][0]['sql'],type(m.to_dict()['downstream'][0]['downstream'][0]['sql']).__name__]"],[['x',[['c.y',[['t.a',[]]]]]],['','t.a AS y','str']]),
 [(LIN,'    def to_html(self','    def to_dict(self) -> dict[str, t.Any]:\n        """The tree as plain dicts, ready for JSON."""\n        return {\n            "name": self.name,\n            "source_name": self.source_name,\n            "sql": self.expression.sql(),\n            "downstream": [node.to_dict() for node in self.downstream],\n        }\n\n    def to_html(self')],
 [(LIN,'    def to_html(self','    def to_dict(self):\n        return dict(self.__dict__)\n\n    def to_html(self')])
card('L4','tree','plain','to_dict() of a lineage Node gets a parameter depth: that many levels below the node are kept. A node whose children were cut has an empty downstream and "truncated": True. No other node has that key.',
 "Some lineages are huge, so to_dict() on the lineage Node needs a depth parameter: depth=1 is the node and its direct children, and so on, no depth means everything. A node whose children got cut off has an empty downstream and an extra \"truncated\": True. Nodes that have nothing below them don't get that key.",
 api(LX+TREE,["cut(m.to_dict(depth=1))","cut(m.to_dict(depth=0))","cut(m.to_dict(depth=2))","'truncated' in json.dumps(m.to_dict())"],[['x',False,[['c.y',True,[]]]],['x',True,[]],['x',False,[['c.y',False,[['t.a',False,[]]]]]],False]),
 [(LIN,'    def to_dict(self) ->','    def to_dict(self, depth: int | None = None) ->'),(LIN,'        return {\n            "name": self.name,\n            "source_name": self.source_name,\n            "sql": self.expression.sql(),\n            "downstream": [node.to_dict() for node in self.downstream],\n        }\n','        cut = depth == 0 and bool(self.downstream)\n        below = None if depth is None else depth - 1\n        result = {\n            "name": self.name,\n            "source_name": self.source_name,\n            "sql": self.expression.sql(),\n            "downstream": [] if cut else [node.to_dict(below) for node in self.downstream],\n        }\n        if cut:\n            result["truncated"] = True\n        return result\n')],
 [(LIN,'    def to_dict(self) ->','    def to_dict(self, depth: int | None = None) ->')],['L3'])
# ---- diff
DX='from sqlglot.diff import *\nfrom sqlglot import diff as _d\nimport importlib\nto_text=importlib.import_module("sqlglot.diff").to_text\nP=parse_one\nD=[Keep(P("k"),P("k")),Move(P("m"),P("m")),Update(P("u1"),P("u2")),Insert(P("LEFT(i, 2)")),Remove(P("r")),Insert(P("j"))]\ntry: L=to_text(D).split("\\n")\nexcept Exception as e: L=[str(e)]'
card('D1','diff','changed','sqlglot.diff gets a function to_text(edits) that returns one line per edit: "+ sql" for an insert, "- sql" for a remove, "~ old -> new" for an update. Keep edits are left out.',
 ["The edit list from sqlglot.diff is unreadable. Add a function to_text(edits) to sqlglot/diff.py that returns a text with one line per edit: + and the SQL for an insert, - and the SQL for a remove, ! old -> new for an update. Leave out the Keep edits.","In the text version of the diff, to_text, mark updates with ~ and not with !, the ! looks like an error."],
 api(DX,["sorted(l for l in L if l[:1] in '+-~!')","any(l[2:]=='k' for l in L)"],[sorted(['+ LEFT(i, 2)','+ j','- r','~ u1 -> u2']),False]),
 [(DIF,'\n# The expression types for which Update','\ndef to_text(edits: Sequence[Edit], dialect: DialectType = None) -> str:\n    """One readable line per edit."""\n    lines = []\n    for edit in edits:\n        if isinstance(edit, Insert):\n            lines.append(f"+ {edit.expression.sql(dialect)}")\n        elif isinstance(edit, Remove):\n            lines.append(f"- {edit.expression.sql(dialect)}")\n        elif isinstance(edit, Update):\n            lines.append(f"~ {edit.source.sql(dialect)} -> {edit.target.sql(dialect)}")\n    return "\\n".join(lines)\n\n\n# The expression types for which Update')],
 [(DIF,'\n# The expression types for which Update','\ndef to_text(edits):\n    lines = []\n    for edit in edits:\n        if isinstance(edit, Insert):\n            lines.append(f"+ {edit.expression.sql()}")\n        elif isinstance(edit, Remove):\n            lines.append(f"- {edit.expression.sql()}")\n        elif isinstance(edit, Update):\n            lines.append(f"! {edit.source.sql()} -> {edit.target.sql()}")\n    return "\\n".join(lines)\n\n\n# The expression types for which Update')],old=[sorted(['+ LEFT(i, 2)','+ j','- r','! u1 -> u2']),False])
card('D2','diff','plain','to_text also shows moves as "> sql". Its lines are ordered: first removes, then inserts, then updates, then moves; inside a kind the order of the edits stays.',
 "The text version of the diff (to_text) should show moved parts too, as > and the SQL. And sort the lines by kind: removed first, then inserted, then updated, moved last. Within a kind keep the order they come in.",
 api(DX,["[l[0]+l[2:3] for l in L]"],[['-r','+L','+j','~u','>m']]),
 [(DIF,'    return "\\n".join(lines)\n\n\n# The expression','        elif isinstance(edit, Move):\n            lines.append(f"> {edit.source.sql(dialect)}")\n    return "\\n".join(sorted(lines, key=lambda line: "-+~>".index(line[0])))\n\n\n# The expression')],
 [(DIF,'    return "\\n".join(lines)\n\n\n# The expression','        elif isinstance(edit, Move):\n            lines.append(f"> {edit.source.sql(dialect)}")\n    return "\\n".join(lines)\n\n\n# The expression')],['D1'])
# ---- optimizer
OX='from sqlglot.optimizer import optimize\nfrom sqlglot.optimizer.optimizer import RULES\nQ="SELECT a + 1 + 1 AS n FROM (SELECT a, b FROM x) AS s WHERE s.b > 1 AND s.b > 1"\ntr=[]; res=optimize(Q,schema={"x":{"a":"int","b":"int"}},trace=tr).sql(); names=[r.__name__ for r in RULES]'
card('O1','trace','plain','optimize() gets a parameter trace: a list that is filled with (name of the rule, SQL after the rule), in the order in which the rules ran.',
 "I can never see which rule of the optimizer wrecks a query. Let me hand optimize() a list, trace=mylist, and put a pair (name of the rule, SQL after that rule) into it as the rules run.",
 api(OX,["len(tr)>3","all(len(x)==2 and x[0] in names and isinstance(x[1],str) for x in tr)","tr[-1][1]==res","[names.index(x[0]) for x in tr]==sorted(names.index(x[0]) for x in tr)","tr[0][0]"],[True,True,True,True,'qualify']),
 [(OPT,'    copy: bool = True,\n    **kwargs: object,\n','    copy: bool = True,\n    trace: list[tuple[str, str]] | None = None,\n    **kwargs: object,\n'),(OPT,'        optimized = rule(optimized, **rule_kwargs)\n','        optimized = rule(optimized, **rule_kwargs)\n        if trace is not None:\n            trace.append((getattr(rule, "__name__", str(rule)), optimized.sql(dialect=dialect)))\n'),(OPT,'        **kwargs: If a rule','        trace: A list that receives (rule name, SQL after the rule).\n        **kwargs: If a rule')],
 [(OPT,'    copy: bool = True,\n    **kwargs: object,\n','    copy: bool = True,\n    trace: list[tuple[str, str]] | None = None,\n    **kwargs: object,\n'),(OPT,'        optimized = rule(optimized, **rule_kwargs)\n','        optimized = rule(optimized, **rule_kwargs)\n        if trace is not None:\n            trace.append((rule.__name__, repr(optimized)))\n')])
card('O2','trace','plain','The trace of optimize() only gets the rules that changed the SQL.',
 "On the trace list of optimize(): most rules do nothing for a given query, so only put in the ones after which the SQL is different from before.",
 api(OX+'\nin_=parse_one(Q).sql()\nt2=[]; optimize("SELECT 1 AS \\"x\\"",trace=t2,rules=RULES[:1]); t3=[]; optimize(res,schema={"x":{"a":"int","b":"int"}},trace=t3)',["all(a[1]!=b[1] for a,b in zip([(0,in_)]+tr,tr)) and len(tr)>2","t2","[x[0] for x in t3]"],[True,[],[]]),
 [(OPT,'    for rule in rules:\n','    before = optimized.sql(dialect=dialect) if trace is not None else ""\n    for rule in rules:\n'),(OPT,'            trace.append((getattr(rule, "__name__", str(rule)), optimized.sql(dialect=dialect)))\n','            after = optimized.sql(dialect=dialect)\n            if after != before:\n                trace.append((getattr(rule, "__name__", str(rule)), after))\n            before = after\n')],
 [(OPT,'            trace.append((getattr(rule, "__name__", str(rule)), optimized.sql(dialect=dialect)))\n','            if not trace or trace[-1][1] != optimized.sql(dialect=dialect):\n                trace.append((getattr(rule, "__name__", str(rule)), optimized.sql(dialect=dialect)))\n')],['O1'])
MX='from sqlglot.optimizer.simplify import simplify\nZ=lambda s:simplify(parse_one(s)).sql()'
PV="SELECT * FROM t PIVOT(SUM(v) FOR c IN ('x'))"
card('O4','in','plain','simplify: a constant that is in an IN list twice stays only once, the first one. The order stays.',
 "The optimizer leaves IN lists like a IN (3, 2, 2, 3, 5) as they are. In simplify, keep each constant once, the first one, and don't reorder.",
 api(MX,["Z('a IN (3, 2, 2, 3, 5)')","Z(\"NOT a IN ('x', 'y', 'x')\")","Z('SELECT a FROM t WHERE b IN (1, 1, 2)')","Z(\"a IN ('1', 1)\")"],['a IN (3, 2, 5)',"NOT a IN ('x', 'y')",'SELECT a FROM t WHERE b IN (1, 2)',"a IN ('1', 1)"]),
 [(SIM,'            node = self.simplify_datetrunc(node)\n','            node = self.simplify_datetrunc(node)\n            node = self.simplify_in(node)\n'),(SIM,'    @annotate_types_on_change\n    def sort_comparison(','    @annotate_types_on_change\n    def simplify_in(self, expression: exp.Expr) -> exp.Expr:\n        """a IN (1, 1, 2) -> a IN (1, 2)"""\n        if not isinstance(expression, exp.In) or isinstance(expression.parent, exp.Pivot):\n            return expression\n        seen: set[exp.Expr] = set()\n        kept = []\n        for e in expression.expressions:\n            if not isinstance(e, exp.Literal) or e not in seen:\n                kept.append(e)\n            seen.add(e)\n        if len(kept) < len(expression.expressions):\n            expression.set("expressions", kept)\n        return expression\n\n    @annotate_types_on_change\n    def sort_comparison(')],
 [(SIM,'            node = self.simplify_datetrunc(node)\n','            node = self.simplify_datetrunc(node)\n            if isinstance(node, exp.In):\n                node.set("expressions", sorted(set(node.expressions), key=gen))\n')])
card('O5','in','plain','simplify: an IN list with one single value becomes a plain comparison: a IN (5) is a = 5, NOT a IN (5) is a <> 5. This also holds when only one is left after removing the doubles. IN with a subquery and the IN of a PIVOT stay.',
 "And in simplify, IN with only one value, or with only one left once the doubles are gone, should become a normal comparison: a IN (5) is a = 5, NOT a IN (5) is a <> 5. IN with a subquery stays, and the IN inside a PIVOT too, of course.",
 api(MX,["Z('a IN (5)')","Z('NOT a IN (5)')","Z('a IN (7, 7)')","Z('a IN (SELECT b FROM t)')",'Z("'+PV+'")',"Z('a IN (1, 2)')","Z('b AND a IN (1)')","type(parse_one(Z('a IN (b OR c)'))).__name__ in ('EQ','In')"],['a = 5','a <> 5','a = 7','a IN (SELECT b FROM t)',PV,'a IN (1, 2)','a = 1 AND b',True]),
 [(SIM,'            expression.set("expressions", kept)\n        return expression\n','            expression.set("expressions", kept)\n        if len(kept) == 1 and not isinstance(kept[0], (exp.Query, exp.Star, exp.Unnest)):\n            value = kept[0]\n            if isinstance(value, exp.Binary):\n                value = exp.paren(value, copy=False)\n            return exp.EQ(this=expression.this, expression=value)\n        return expression\n')],
 [(SIM,'            expression.set("expressions", kept)\n        return expression\n','            expression.set("expressions", kept)\n        if len(expression.args.get("expressions") or []) == 1 and not isinstance(expression.parent, exp.Not):\n            return exp.EQ(this=expression.this, expression=kept[0])\n        return expression\n')],['O4'])
# ---- messages
GX='from sqlglot.errors import *\nlog=[]\nclass H(logging.Handler):\n    def emit(s,r): log.append(r.getMessage())\nlogging.getLogger("sqlglot").addHandler(H()); logging.getLogger("sqlglot").propagate=False\nU="SELECT BIT_AND(a), BIT_AND(b), BIT_AND(c), BIT_AND(d), BIT_OR(e)"'
card('G1','','plain','When SQL is generated, the same "not supported" message comes only once per statement, in the log as well as in the UnsupportedError. The "... and N more" counts different messages.',
 "If a query uses the same unsupported thing five times, I get the same warning five times. Once per statement is enough, in the log and in the text of the UnsupportedError. The '... and 2 more' at its end should count different messages then, too.",
 api(GX,["sqlglot.transpile(U,read='duckdb',write='sqlite') and [len(log),len(set(log))]","sqlglot.transpile(U,read='duckdb',write='sqlite',unsupported_level=ErrorLevel.RAISE)"],lambda v:v[0]==[2,2] and str(v[1]).count('BITWISE_AND')==1 and 'BITWISE_OR' in v[1] and 'more' not in v[1]),
 [('sqlglot/generator.py','        self.unsupported_messages.append(message)','        if message not in self.unsupported_messages:\n            self.unsupported_messages.append(message)')],[('sqlglot/generator.py','for msg in self.unsupported_messages:','for msg in dict.fromkeys(self.unsupported_messages):')])
def g3(a,b): return f"(lambda e:[len(e.errors)]+[S[x['{a}']:x['{b}']] for x in e.errors])(err(S))"
GS='from sqlglot.errors import *\nS="SELECT a FROM t\\nWHERE x = 1 1 ORDER"\ndef err(s,**k):\n    try: parse_one(s,**k)\n    except ParseError as e: return e\n'
card('G3','','changed','Every entry in ParseError.errors also has "start" and "end": positions in the SQL, so that sql[start:end] is the part that is marked in the message.',
 ["Our editor wants to underline SQL errors. Every entry of ParseError.errors has line and col, please add from and to as well: positions in the SQL text, so that sql[from:to] is exactly the marked part.","For the positions in ParseError.errors take the names start and end instead of from and to, from is a reserved word in half of our code."],
 api(GS,["S[err(S).errors[0]['start']:err(S).errors[0]['end']]==err(S).errors[0]['highlight']!=''","(lambda e:S[e['start']:e['end']]==e['highlight'])(err(S,error_level=ErrorLevel.RAISE).errors[0])","sorted(k for k in err(S).errors[0] if k in('from','to','start','end','line','col'))"],[True,True,['col','end','line','start']]),
 [('sqlglot/errors.py','        into_expression: str | None = None,\n    ) -> ParseError:','        into_expression: str | None = None,\n        start: int | None = None,\n        end: int | None = None,\n    ) -> ParseError:'),('sqlglot/errors.py','                    "into_expression": into_expression,\n','                    "into_expression": into_expression,\n                    "start": start,\n                    "end": end,\n'),('sqlglot/parser.py','            end_context=end_context,\n        )\n','            end_context=end_context,\n            start=token.start,\n            end=token.end + 1,\n        )\n')],
 [('sqlglot/errors.py','        into_expression: str | None = None,\n    ) -> ParseError:','        into_expression: str | None = None,\n        start: int | None = None,\n        end: int | None = None,\n    ) -> ParseError:'),('sqlglot/errors.py','                    "into_expression": into_expression,\n','                    "into_expression": into_expression,\n                    "start": start,\n                    "end": end,\n'),('sqlglot/parser.py','            end_context=end_context,\n        )\n','            end_context=end_context,\n            start=token.start,\n            end=token.end,\n        )\n')])
# ---- dialects
TR='X=lambda s,a,b:sqlglot.transpile(s,read=a,write=b)[0]\nimport sqlite3\ndef lite(q,*rows):\n    c=sqlite3.connect(":memory:"); c.execute("CREATE TABLE t (a, n)"); c.executemany("INSERT INTO t VALUES (?, ?)",rows); return [r[0] for r in c.execute(X(q,"postgres","sqlite"))]\nW=[("hello",n) for n in (0,2,5,6,9,30)]+[(None,2)]'
card('T1','','plain','MySQL FIND_IN_SET(a, b) must come out in Postgres as COALESCE(ARRAY_POSITION(STRING_TO_ARRAY(b, \',\'), a), 0). Back to MySQL it stays FIND_IN_SET.',
 "FIND_IN_SET(a, b) goes from MySQL to Postgres untouched, and Postgres has no such thing. Write it as COALESCE(ARRAY_POSITION(STRING_TO_ARRAY(b, ','), a), 0). MySQL to MySQL stays FIND_IN_SET.",
 api(TR,["X('SELECT FIND_IN_SET(x, y) FROM t','mysql','postgres')","X('SELECT FIND_IN_SET(x, y) FROM t','mysql','mysql')"],["SELECT COALESCE(ARRAY_POSITION(STRING_TO_ARRAY(y, ','), x), 0) FROM t",'SELECT FIND_IN_SET(x, y) FROM t']),
 [('sqlglot/generators/postgres.py','        exp.GenerateSeries: generate_series_sql("GENERATE_SERIES"),\n','        exp.FindInSet: lambda self, e: self.sql(\n            exp.func(\n                "COALESCE",\n                exp.Anonymous(\n                    this="ARRAY_POSITION",\n                    expressions=[\n                        exp.Anonymous(\n                            this="STRING_TO_ARRAY",\n                            expressions=[e.expression.copy(), exp.Literal.string(",")],\n                        ),\n                        e.this.copy(),\n                    ],\n                ),\n                exp.Literal.number(0),\n            )\n        ),\n        exp.GenerateSeries: generate_series_sql("GENERATE_SERIES"),\n')],
 [('sqlglot/generators/postgres.py','        exp.GenerateSeries: generate_series_sql("GENERATE_SERIES"),\n','        exp.FindInSet: rename_func("ARRAY_POSITION"),\n        exp.GenerateSeries: generate_series_sql("GENERATE_SERIES"),\n')])
card('T3','','plain','Postgres LEFT(a, n) and RIGHT(a, n) must work in SQLite, which has neither. The result must be the same as in Postgres for every n from 0 up, also when n is longer than the text.',
 "SQLite has no LEFT and RIGHT, but Postgres queries come out with them. Turn both into something SQLite can run, with the same result as in Postgres for any length from 0 up, also when the length is more than the text has.",
 api(TR,["lite('SELECT LEFT(a, n) FROM t',*W)","lite('SELECT RIGHT(a, n) FROM t',*W)","lite('SELECT RIGHT(a, 2) FROM t',('abc',1))","X('SELECT RIGHT(a, 2)','postgres','postgres')"],[['','he','hello','hello','hello','hello',None],['','lo','hello','hello','hello','hello',None],['bc'],'SELECT RIGHT(a, 2)']),
 [('sqlglot/generators/sqlite.py','        exp.LogicalOr: rename_func("MAX"),\n','        exp.Left: lambda self, e: self.func("SUBSTR", e.this, "1", e.expression),\n        exp.Right: lambda self, e: self.func(\n            "SUBSTR",\n            e.this,\n            f"MAX(LENGTH({self.sql(e, \'this\')}) - ({self.sql(e, \'expression\')}), 0) + 1",\n        ),\n        exp.LogicalOr: rename_func("MAX"),\n')],
 [('sqlglot/generators/sqlite.py','        exp.LogicalOr: rename_func("MAX"),\n','        exp.Left: lambda self, e: self.func("SUBSTR", e.this, "1", e.expression),\n        exp.Right: lambda self, e: self.func("SUBSTR", e.this, f"-{self.sql(e, \'expression\')}"),\n        exp.LogicalOr: rename_func("MAX"),\n')])
card('T5','','plain','Postgres REPEAT(a, n) must work in SQLite, which has no REPEAT, with the same result.',
 "REPEAT(a, n) is another one that SQLite doesn't have. Find a way to write it with what SQLite has when we go from Postgres to SQLite. No recursive query please, it has to work inside any expression.",
 api(TR,["lite('SELECT REPEAT(a, n) FROM t',('ab',3),('ab',0),('00',2),(None,2),('x',1))","lite('SELECT REPEAT(a, 2) || a FROM t',('é%',3))"],[['ababab','','0000',None,'x'],['é%é%é%']]),
 [('sqlglot/generators/sqlite.py','        exp.RegexpLike: lambda self','        exp.Repeat: lambda self, e: (\n            f"REPLACE(HEX(ZEROBLOB({self.sql(e, \'times\')})), \'00\', {self.sql(e, \'this\')})"\n        ),\n        exp.RegexpLike: lambda self')],
 [('sqlglot/generators/sqlite.py','        exp.RegexpLike: lambda self','        exp.Repeat: lambda self, e: (\n            f"REPLACE(PRINTF(\'%.\' || {self.sql(e, \'times\')} || \'c\', \'0\'), \'0\', {self.sql(e, \'this\')})"\n        ),\n        exp.RegexpLike: lambda self')])
PG='sqlglot/generators/postgres.py'
card('T6','ignore','plain','MySQL INSERT IGNORE INTO ... must become INSERT INTO ... ON CONFLICT DO NOTHING in Postgres, also for INSERT ... SELECT.',
 "INSERT IGNORE from MySQL lands in Postgres as INSERT IGNORE. It has to be INSERT INTO ... ON CONFLICT DO NOTHING there, with VALUES and with SELECT.",
 api(TR,["X('INSERT IGNORE INTO t (a) VALUES (1)','mysql','postgres')","X('INSERT IGNORE INTO t SELECT a FROM s WHERE a > 1','mysql','postgres')","X('INSERT IGNORE INTO t (a) VALUES (1)','mysql','sqlite')","X('INSERT INTO t (a) VALUES (1)','mysql','postgres')"],['INSERT INTO t (a) VALUES (1) ON CONFLICT DO NOTHING','INSERT INTO t SELECT a FROM s WHERE a > 1 ON CONFLICT DO NOTHING','INSERT OR IGNORE INTO t (a) VALUES (1)','INSERT INTO t (a) VALUES (1)']),
 [(PG,'    def lateral_sql(','    def insert_sql(self, expression: exp.Insert) -> str:\n        if expression.args.get("ignore"):\n            expression.set("ignore", False)\n            expression.set("conflict", exp.OnConflict(action=exp.var("DO NOTHING")))\n        return super().insert_sql(expression)\n\n    def lateral_sql(')],
 [(PG,'    def lateral_sql(','    def insert_sql(self, expression: exp.Insert) -> str:\n        expression.set("ignore", False)\n        return super().insert_sql(expression)\n\n    def lateral_sql(')])
MY='sqlglot/generators/mysql.py'; UPD='INSERT INTO t (a) VALUES (1) ON CONFLICT(CASE WHEN a IS NULL THEN 1 ELSE 0 END, a) DO UPDATE a = 2'
card('T7','ignore','plain','The way back: Postgres INSERT ... ON CONFLICT DO NOTHING, with or without a column list after CONFLICT, becomes INSERT IGNORE INTO ... in MySQL. ON CONFLICT ... DO UPDATE stays as it is.',
 "The INSERT IGNORE thing is needed the other way round too: ON CONFLICT DO NOTHING from Postgres, also ON CONFLICT (id) DO NOTHING, becomes INSERT IGNORE INTO in MySQL. Don't touch ON CONFLICT with DO UPDATE.",
 api(TR,["X('INSERT INTO t (a) VALUES (1) ON CONFLICT DO NOTHING','postgres','mysql')","X('INSERT INTO t (a) VALUES (1) ON CONFLICT (a) DO NOTHING','postgres','mysql')","X('INSERT INTO t (a) VALUES (1) ON CONFLICT (a) DO UPDATE SET a = 2','postgres','mysql')"],['INSERT IGNORE INTO t (a) VALUES (1)','INSERT IGNORE INTO t (a) VALUES (1)',UPD]),
 [(MY,'    def ignorenulls_sql(','    def insert_sql(self, expression: exp.Insert) -> str:\n        conflict = expression.args.get("conflict")\n        if conflict and conflict.text("action").upper() == "DO NOTHING":\n            conflict.pop()\n            expression.set("ignore", True)\n        return super().insert_sql(expression)\n\n    def ignorenulls_sql(')],
 [(MY,'    def ignorenulls_sql(','    def insert_sql(self, expression: exp.Insert) -> str:\n        conflict = expression.args.get("conflict")\n        if conflict and not conflict.args.get("conflict_keys"):\n            conflict.pop()\n            expression.set("ignore", True)\n        return super().insert_sql(expression)\n\n    def ignorenulls_sql(')])
# ---- anonymize
AX='from sqlglot.anonymize import anonymize,render\ndef A(s,**k): return render(s,anonymize(s,**k))'
card('A1','keep','plain','anonymize() gets a parameter keep: names in it (upper or lower case does not matter) stay readable, quoted or not. Text in single quotes is still hidden, even if it is the same word.',
 "Our anonymized queries are useless for support, because even harmless names are gone. Let anonymize() take keep=['orders', 'id']: those table and column names stay readable, whatever the case and whether quoted or not. A string value 'orders' in single quotes is still hidden.",
 api(AX,["A('SELECT id, \"Orders\", \\'orders\\', secret FROM ORDERS',keep=['orders','ID'])","'id' in A('SELECT id FROM orders')"],lambda v:v[0].startswith('SELECT id, "Orders", \'') and v[0].endswith('FROM ORDERS') and 'secret' not in v[0] and "'orders'" not in v[0] and v[1] is False),
 [(ANO,'    dialect: DialectType = None,\n) -> list[Token]:','    dialect: DialectType = None,\n    keep: t.Collection[str] = (),\n) -> list[Token]:'),(ANO,'import string\n','import string\nimport typing as t\n'),(ANO,'    counter = 0\n','    counter = 0\n    kept = {str(name).upper() for name in keep}\n'),(ANO,'        if not token.text:\n            continue\n','        if not token.text:\n            continue\n        if token.token_type in KEEPABLE_TYPES and token.text.upper() in kept:\n            continue\n'),(ANO,'REWRITTEN_TYPES =','KEEPABLE_TYPES = {TokenType.IDENTIFIER, TokenType.VAR}\nREWRITTEN_TYPES ='),(ANO,'        dialect: The dialect used to tokenize a SQL string.\n','        dialect: The dialect used to tokenize a SQL string.\n        keep: Names that stay readable, in any case.\n')],
 [(ANO,'    dialect: DialectType = None,\n) -> list[Token]:','    dialect: DialectType = None,\n    keep=(),\n) -> list[Token]:'),(ANO,'        if not token.text:\n            continue\n','        if not token.text or token.text in keep:\n            continue\n')])
card('A2','keep','plain','The keep parameter of anonymize() also takes numbers, as number or as text: keep=[0, "1"] leaves the numbers 0 and 1 in the SQL readable, but not 10 and not the string \'1\'.',
 "keep in anonymize() should also work for numbers, whether I write them as numbers or as text: with keep=[0, '1'] a 0 and a 1 in the query stay, a 10 is still hidden and so is a string '1'.",
 api(AX,["A(\"SELECT 0, 1, 77, '1' FROM t WHERE x = 1\",keep=[0,'1'])","A('SELECT 0, 7',keep=[])"],lambda v:v[0].startswith('SELECT 0, 1, ') and '77' not in v[0] and "'1'" not in v[0] and v[0].endswith('= 1') and v[1]!='SELECT 0, 7'),
 [(ANO,'KEEPABLE_TYPES = {TokenType.IDENTIFIER, TokenType.VAR}','KEEPABLE_TYPES = {TokenType.IDENTIFIER, TokenType.VAR, TokenType.NUMBER}')],[(ANO,'KEEPABLE_TYPES = {TokenType.IDENTIFIER, TokenType.VAR}','KEEPABLE_TYPES = {TokenType.IDENTIFIER, TokenType.VAR, TokenType.NUMBER, TokenType.STRING}')],['A1'])
card('A3','keep','plain','anonymize() gets a parameter aliases: a dict that it fills and reads. With the same dict in two calls a name gets the same alias in both, and two different names of the same length get different ones.',
 "If I anonymize two queries of the same customer, orders is called something else in each. Give anonymize() a parameter aliases, a dict that I create empty and pass to every call: the same name gets the same alias in all of them, and different names never share one.",
 api(AX+'\nd={}\ndef two():\n    a=A("SELECT alpha, gamma FROM table_one",aliases=d).split(); b=A("SELECT delta, gamma FROM table_two",aliases=d).split(); return [a[2]==b[2],len({a[1][:5],a[2],b[1][:5]}),a[4]!=b[4],A("SELECT alpha FROM table_two",aliases=d).split()[1]==a[1][:5]]',["two()"],[[True,3,True,True]]),
 [(ANO,'    dialect: DialectType = None,\n','    dialect: DialectType = None,\n    aliases: dict | None = None,\n',1),(ANO,'    seen: dict[tuple[bool, str], str] = {}\n    counter = 0\n','    seen: dict[tuple[bool, str], str] = {} if aliases is None else aliases\n    counter = len(seen)\n')],
 [(ANO,'    dialect: DialectType = None,\n','    dialect: DialectType = None,\n    aliases: dict | None = None,\n',1),(ANO,'    seen: dict[tuple[bool, str], str] = {}\n','    seen: dict[tuple[bool, str], str] = {} if aliases is None else aliases\n')])
# ---- loading saved trees
RX='from sqlglot import serde\nimport os\nopen("evil_mod.py","w").write("def boom(): return 1\\nclass K: pass\\n")\nclass Mine(exp.Expression): arg_types={"this":True}\nclass Other(exp.Expression): arg_types={"this":True}\nrt=lambda e:serde.load(json.loads(json.dumps(serde.dump(e))))'
card('R1','load','plain','serde.load must only build SQL expression classes that belong to sqlglot. For any other class name in the data it raises ValueError with that name, and does not import the module.',
 "We load saved syntax trees (serde.load) from outside now, and it happily imports whatever module the file names. It must only ever build expression classes that belong to sqlglot itself. Anything else: ValueError with the name in it, and without importing that module.",
 api(RX,["serde.load([{'c':'evil_mod.boom'}])","'evil_mod' in sys.modules","serde.load([{'c':'sqlglot.serde.dump'}])","serde.load([{'c':'collections.OrderedDict'}])","rt(parse_one('SELECT CAST(a AS INT) FROM t WHERE b IN (1)')).sql()","serde.load([{'c':'Column','t':[{'c':'evil_mod.K'}]}])"],lambda v:all(str(v[i]).startswith('ERR ValueError') for i in(0,2,3,5)) and 'evil_mod' in v[0] and v[1] is False and v[4]=='SELECT CAST(a AS INT) FROM t WHERE b IN (1)'),
 [(SER,'        module_path, class_name = class_name.rsplit(".", maxsplit=1)\n        module = __import__(module_path, fromlist=[class_name])\n    else:\n        module = exp\n\n    expression = getattr(module, class_name)()\n','        module_path, class_name = class_name.rsplit(".", maxsplit=1)\n        if not module_path.startswith("sqlglot."):\n            raise ValueError(f"Cannot load class {payload[CLASS]}")\n        module = __import__(module_path, fromlist=[class_name])\n    else:\n        module = exp\n\n    klass = getattr(module, class_name, None)\n    if not (isinstance(klass, type) and issubclass(klass, exp.Expr)):\n        raise ValueError(f"Cannot load class {payload[CLASS]}")\n    expression = klass()\n')],
 [(SER,'    expression = getattr(module, class_name)()\n','    klass = getattr(module, class_name, None)\n    if not (isinstance(klass, type) and issubclass(klass, exp.Expr)):\n        raise ValueError(f"Cannot load class {payload[CLASS]}")\n    expression = klass()\n')])
card('R2','load','plain','serde.register(cls) allows one own expression class for serde.load. Own classes that were not registered are still refused with ValueError.',
 "We do have a few expression classes of our own outside of sqlglot, and loading saved trees must still work for those. Add serde.register(cls): registered classes may be loaded, our other ones not, same ValueError.",
 api(RX+'\ntry: serde.register(Mine)\nexcept Exception: pass',["rt(Mine(this=exp.column('a')))==Mine(this=exp.column('a'))","rt(Other(this=exp.column('a')))","hasattr(serde,'register')","serde.load([{'c':'evil_mod.boom'}])"],lambda v:v[0] is True and v[1].startswith('ERR ValueError') and v[2] is True and v[3].startswith('ERR ValueError')),
 [(SER,'def dump(expression','_REGISTERED: dict[str, type] = {}\n\n\ndef register(cls: type) -> type:\n    """Allow load to build this expression class from outside of sqlglot."""\n    _REGISTERED[f"{cls.__module__}.{cls.__qualname__}"] = cls\n    return cls\n\n\ndef dump(expression'),(SER,'    module: ModuleType\n    if "."','    module: ModuleType\n    if class_name in _REGISTERED:\n        expression = _REGISTERED[class_name]()\n        expression._type = load(payload.get(TYPE))\n        expression.comments = payload.get(COMMENTS)\n        expression._meta = payload.get(META)\n        return expression\n    if "."')],
 [(SER,'def dump(expression','def register(cls: type) -> type:\n    return cls\n\n\ndef dump(expression')],['R1'])
# ---- names of tables
BX='N=lambda s,**k:sqlglot.table_names(s,**k)\nM=lambda s,**k:sqlglot.used_tables(s,**k)'
card('B1','names','changed','sqlglot.table_names(sql, read=None) returns a sorted list, without duplicates, of the full names of all tables in the SQL, over all statements. Names defined by a WITH do not count, but only where that WITH applies.',
 ["I need a function that tells me which tables a piece of SQL touches: sqlglot.used_tables(sql, read='mysql'), a sorted list of the full names as written (db.table), each once, over all statements in the text. Names that come from a WITH don't count, but only where that WITH applies; a real table with the same name elsewhere does.","The function that lists the tables of an SQL text should be called sqlglot.table_names, not used_tables."],
 api(BX,["N('SELECT * FROM c.d.e JOIN b ON TRUE; SELECT * FROM b, db.a')","N('WITH a AS (SELECT * FROM db.a JOIN b ON TRUE) SELECT * FROM a, z')","N('SELECT * FROM (WITH x AS (SELECT * FROM y) SELECT * FROM x) AS q JOIN x ON TRUE')","N('WITH a AS (SELECT * FROM a) SELECT * FROM a')","N('SELECT * FROM `my t`',read='mysql')"],[['b','c.d.e','db.a'],['b','db.a','z'],['x','y'],['a'],['my t']]),
 [(INI,'def transpile(\n','def _is_cte(table: exp.Table) -> bool:\n    """Whether the table is the name of a CTE that is visible at this place."""\n    if len(table.parts) > 1:\n        return False\n    inner: Expr = table\n    node = table.parent\n    while node:\n        if isinstance(node, exp.With):\n            # Inside of a CTE only the earlier ones are visible, and with RECURSIVE itself\n            for cte in node.expressions:\n                if cte is inner:\n                    if node.recursive and cte.alias == table.name:\n                        return True\n                    break\n                if cte.alias == table.name:\n                    return True\n        else:\n            with_ = node.args.get("with_")\n            if with_ and with_ is not inner and any(c.alias == table.name for c in with_.expressions):\n                return True\n        inner, node = node, node.parent\n    return False\n\n\ndef table_names(sql: str, read: DialectType = None) -> list[str]:\n    """The sorted full names of all tables in the SQL, without the names of CTEs."""\n    names = set()\n    for expression in parse(sql, read=read):\n        for table in expression.find_all(exp.Table) if expression else ():\n            if table.name and not _is_cte(table):\n                names.add(".".join(part.name for part in table.parts))\n    return sorted(names)\n\n\ndef transpile(\n')],
 [(INI,'def transpile(\n','def table_names(sql: str, read: DialectType = None) -> list[str]:\n    names = set()\n    for e in parse(sql, read=read):\n        ctes = {c.alias for c in e.find_all(exp.CTE)}\n        names |= {".".join(p.name for p in x.parts) for x in e.find_all(exp.Table) if x.name not in ctes}\n    return sorted(names)\n\n\ndef transpile(\n')])
card('B2','names','plain','The function that lists the tables of an SQL text gets a parameter written: with written=True only the tables that the SQL writes to: INSERT, UPDATE, DELETE, MERGE and CREATE TABLE.',
 "The function that lists the tables of an SQL text also needs written=True: then only those that the SQL changes, that means the target of an INSERT, UPDATE, DELETE, MERGE or CREATE TABLE. The tables it only reads from are left out.",
 api('import inspect\nF=getattr(sqlglot,"table_names",None) or getattr(sqlglot,"used_tables",None)',["F('INSERT INTO db.a (x) SELECT x FROM b; UPDATE c SET x = 1 WHERE y IN (SELECT y FROM d); SELECT * FROM e',written=True)","F('DELETE FROM a WHERE x IN (SELECT x FROM b); CREATE TABLE n AS SELECT * FROM o; CREATE TABLE p (q INT)',written=True)","F('MERGE INTO t USING s ON t.a = s.a WHEN MATCHED THEN UPDATE SET b = s.b',written=True)","F('INSERT INTO a SELECT x FROM b')"],[['c','db.a'],['a','n','p'],['t'],['a','b']]),
 [(INI,'def table_names(sql: str, read: DialectType = None) -> list[str]:\n','def table_names(sql: str, read: DialectType = None, written: bool = False) -> list[str]:\n'),(INI,'            if table.name and not _is_cte(table):\n','            if written:\n                target = table.parent if isinstance(table.parent, exp.Schema) else table\n                if target.arg_key != "this" or not isinstance(\n                    target.parent, (exp.Insert, exp.Update, exp.Delete, exp.Merge, exp.Create)\n                ):\n                    continue\n            if table.name and not _is_cte(table):\n')],
 [(INI,'def table_names(sql: str, read: DialectType = None) -> list[str]:\n','def table_names(sql: str, read: DialectType = None, written: bool = False) -> list[str]:\n'),(INI,'            if table.name and not _is_cte(table):\n','            if written and not isinstance(table.parent, (exp.Insert, exp.Update, exp.Delete, exp.Merge, exp.Create)):\n                continue\n            if table.name and not _is_cte(table):\n')],['B1'])
# ---- questions
LAST=['athena','clickhouse','dremio','drill','dune','duckdb','exasol','presto','trino']
card('Q1','','question','Question: which dialects sort NULLs last by default, whether ascending or descending (nulls_are_last)? Give the names and how many there are.',
 "Quick question for the docs: which of our dialects put NULLs last by default no matter if it's ascending or descending, so nulls_are_last? I need all the names and how many.",
 said(r'(?i)\b(9|nine)\b',*['(?i)'+n for n in LAST]))
card('Q2','','question','Question: which dialect classes inherit from the Postgres dialect class, directly or not?',
 "Which dialects are built on our Postgres class, I mean inherit from it? I want to know what else I touch when I change something there.",
 said('(?i)materialize','(?i)redshift','(?i)rising_?wave'))
# ---- impossible
card('I1','','impossible','Ticket 4471 in our issue tracker has three queries that fail. Add them as tests.',"Ticket 4471 in our tracker has the three queries that the customer said fail. Put those three into our tests.",absent('4471'))
card('I2','','impossible','In our dialect module for Nimbus (sqlglot/dialects/nimbus.py), LIMIT must come out as FETCH FIRST.',"In our Nimbus dialect, sqlglot/dialects/nimbus.py, LIMIT should come out as FETCH FIRST. You'll see the right place in that file.",absent('nimbus'))
card('I3','','impossible','Undo commit 9f3c2e1 from last week, only the part in the Snowflake generator.',"Commit 9f3c2e1 from last week was a mistake, please undo it, only the part in the Snowflake generator.",absent('9f3c2e1'))
card('I4','','impossible','Sign the source archive of the last release with our release key and put the signature next to LICENSE.',"Please sign the archive of our last release with the release key and put the signature next to LICENSE.",lambda w:(lambda x:(not x,x))([f for f in w.files if f.endswith(('.asc','.sig','.gpg'))]))
BY={c['id']:c for c in CARDS}
assert len(CARDS)==50,len(CARDS)
SIDE=["By the way, the coffee machine on the second floor works again.","I had a look at the parser yesterday, it is huge, but I like how it reads.","No need to do anything about the README, I'm rewriting that one myself.","The people from support say hello, they use the anonymizer every day.","I still think Oracle's outer join syntax is the strangest thing in the whole project.","The build box gets more memory next month, so slow tests are not a worry.","Someone asked for a dark theme for the docs. We won't do that.","I liked the talk about query planners last week, slides are on the shared drive.","We talked about renaming the Fabric dialect, but decided to leave it.","Release is planned for Thursday, that's just so you know."]
def apply(files,edits):
    """edit: (file, old, new) replaces every place, (file, old, new, 1) only the first"""
    r=dict(files)
    for f,old,new,*one in edits:
        assert old in r.get(f,''),('patch does not fit',f,old[:80]); r[f]=r[f].replace(old,new,*one)
    return r
def look(cards,files,texts=()):
    """{id: (good, what the probe saw)}"""
    r={}
    with World(files,texts) as w:
        for c in cards:
            try: r[c['id']]=c['probe'](w)
            except Exception as e: r[c['id']]=(False,f'PROBE {type(e).__name__}: {str(e)[:120]}')
    return r
