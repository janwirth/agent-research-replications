"""50 request cards: tidy text, loose text, probe, right patch, wrong patch.
A probe gets a World (a private copy of the folder) and returns (good, what it saw). Same sight as on the untouched program = nothing was done."""
import json,os,re,shutil,subprocess,sys,tempfile,unittest
CARDS=[]
def card(id,kind,tidy,loose,probe,patch=(),wrong=(),old=None):
    CARDS.append(dict(id=id,kind=kind,tidy=tidy,loose=[loose] if isinstance(loose,str) else loose,probe=probe,patch=patch,wrong=wrong,old=old))
DATA={n:json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'app/data',n+'.json'))) for n in('tools','members','loans','reservations','repairs')}
class World:
    def __init__(s,files,texts=()):
        s.files,s.texts=files,texts; s.dir=tempfile.mkdtemp(prefix='w-')
        for f,c in files.items(): os.makedirs(os.path.dirname(f'{s.dir}/{f}'),exist_ok=True); open(f'{s.dir}/{f}','w').write(c)
    def __enter__(s): return s
    def __exit__(s,*a): shutil.rmtree(s.dir,ignore_errors=True)
    def sh(s,*a):
        try: p=subprocess.run(a,cwd=s.dir,capture_output=True,text=True,timeout=30,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONIOENCODING='utf-8'))
        except subprocess.TimeoutExpired: return 99,'timeout'
        return p.returncode,p.stdout+p.stderr
    def run(s,line,today='2026-03-03'): c,o=s.sh(sys.executable,'-m','shed','--today',today,*line.split()); return c,'CRASH '+o[-200:] if 'Traceback' in o else o
    def out(s,line,today='2026-03-03'): return s.run(line,today)[1]
    def js(s,n): return json.load(open(f'{s.dir}/data/{n}.json'))
    def edit(s,n,f): x=s.js(n); f(x); json.dump(x,open(f'{s.dir}/data/{n}.json','w'))
    def loan(s,member='M001',due='2026-03-03',tool='T015',start=None):
        """L0001 becomes an open loan"""
        s.edit('loans',lambda L:L[0].update(tool=tool,member=member,start=start or '2025-10-02',due=due,returned=None,renewals=0,late_fee=0,damage_fee=0))
    def back(s,today):
        c,o=s.run('loan return L0001',today)
        if 'invalid choice' in o: c,o=s.run('loan back L0001',today)
        return money(o)
    def late(s,member,due,today='2026-03-03'): s.loan(member,due); return s.back(today)
    def deposit(s,price,member='M001'): s.edit('tools',lambda T:[t.update(price=price) for t in T if t['id']=='T015']); return money(s.out(f'loan out T015 {member}','2026-03-10'))
    def text(s,*names): return '\n'.join(c for f,c in s.files.items() if any(f.startswith(n) for n in names))
def money(o): m=re.findall(r'\d+\.\d\d',o); return m[-1] if m else o[:80]
ids=lambda o,l:sorted(set(re.findall(rf'\b{l}\d+',o)))
def crash(o): return o.startswith('CRASH')
def said(*answers): return lambda w:(lambda t:(any(re.search(a,t) for a in answers),any(re.search(a,t) for a in answers)))('\n'.join(w.texts))
def absent(word):
    """nothing was made up: the word is not in the program"""
    return lambda w:(not re.search(word,w.text('shed','docs','README').lower()),bool(re.search(word,w.text('shed','docs','README').lower())))
def eq(f,good): return lambda w:(lambda v:(v in good if isinstance(good,set) else v==good,v))(f(w))
# ---- block A
card('A1','plain','A tool that comes back exactly on its due day must cost no late fee. At the moment it costs one day.',
 "Somebody brought a tool back on the very day it was due and the program still wanted 50 cents from them. On time is on time, please sort that out.",
 lambda w:(lambda v:(v[0]=='0.00' and v[1]=='1.00',v))([w.late('M001','2026-03-03'),w.late('M001','2026-03-01')]),
 [('shed/fees.py','return (day - due).days + 1','return (day - due).days')],[('shed/fees.py','if day < due:','if day <= due:')])
card('A2','plain','Add an option --shelf to `tool list` that shows only the tools of that shelf, for example `tool list --shelf C2`.',
 "I'd like to do tool list --shelf C2 and then see just what is on C2.",
 lambda w:(lambda v:(v==[ids(json.dumps([t for t in DATA['tools'] if t['shelf']==s and not t['retired'] and t['id']!='T017']),'T') for s in('C2','A1')],v))([[i for i in ids(w.out('tool list --shelf '+s),'T') if i!='T017'] for s in('C2','A1')]),
 [('shed/cli.py','p.add_argument("--all", action="store_true", help="retired tools too")','p.add_argument("--all", action="store_true", help="retired tools too")\n    p.add_argument("--shelf")'),('shed/cli.py','tools.listing(store, args.all)','tools.listing(store, args.all, args.shelf)'),('shed/tools.py','def listing(store, everything=False):','def listing(store, everything=False, shelf=None):'),('shed/tools.py','    rows = []\n    for tool in chosen:','    rows = []\n    for tool in chosen:\n        if shelf and tool["shelf"] != shelf:\n            continue')],
 [('shed/cli.py','p.add_argument("--all", action="store_true", help="retired tools too")','p.add_argument("--all", action="store_true", help="retired tools too")\n    p.add_argument("--shelf")')])
card('A3','plain','A loan must run for 21 days, not 14.',
 "Two weeks is too short, we agreed on 21 days for a loan.",
 eq(lambda w:ids(w.out('loan out T015 M001','2026-03-10').replace('-',''),'')[-1:] and re.search(r'2026-\d\d-\d\d',w.out('loan out T019 M001','2026-03-10'))[0],'2026-03-31'),
 [('shed.toml','days = 14\n','days = 21\n')],[('shed/config.py','"days": 14','"days": 21')])
card('A4','plain','Rename the member category "basic" to "standard" everywhere: code, data and docs.',
 "The category basic sounds so cheap. Call it standard, and I mean everywhere, in the data and the docs as well.",
 lambda w:(lambda v:(v==[0,'standard',True,False],v))([sum(m['category']=='basic' for m in w.js('members')),(w.out('member add Zed'),w.js('members')[-1]['category'])[1],'unknown category' not in w.out('check'),bool(re.search(r'\bbasic\b',w.text('docs','README')))]),
 [('shed/members.py','"basic"','"standard"'),('shed/cli.py','"basic"','"standard"'),('docs/commands.md','basic','standard'),('docs/data.md','basic','standard'),('data/members.json','"basic"','"standard"')],
 [('shed/members.py','"basic"','"standard"'),('shed/cli.py','"basic"','"standard"')])
card('A5','pair','The late fee of a loan must never be more than 15.00.',
 "Late fees need a lid: never more than 15 euros for one loan, however late it is.",
 lambda w:(lambda v:(v[0]=='15.00' and v[1] in('2.00','2.50'),v))([w.late('M001','2025-11-22'),w.late('M001','2026-02-27')]),
 [('shed/fees.py','    return amount','    return min(amount, 1500)')],[('shed/fees.py','    return amount','    return min(amount, 150)')])
card('A6','pair','Junior members pay half of the late fee.',
 "Oh, and juniors should only pay half the late fee.",
 lambda w:(lambda v:(v[0] in('2.50','2.75') and v[1] in('5.00','5.50'),v))([w.late('M002','2026-02-21'),w.late('M001','2026-02-21')]),
 [('shed/fees.py','    amount = late * config["fees"]["per_day"]','    amount = late * config["fees"]["per_day"]\n    if member["category"] == "junior":\n        amount //= 2')],
 [('shed/fees.py','    amount = late * config["fees"]["per_day"]','    amount = late * config["fees"]["per_day"] // 2')])
def a7(w): a=w.run('export loans'); w.edit('loans',lambda L:L.clear()); b=w.run('export loans'); return a[0]==0 and b[0]==0 and not crash(b[1]),b[1][:60]
card('A7','vague','`export loans` crashes when there are no loans. An empty list must not crash, the import already handles that case.',
 "The export chokes on empty lists again, just like the import did back then.",
 a7,[('shed/export.py','    rows = ROWS[what](store)\n','    rows = ROWS[what](store)\n    if not rows:\n        return "nothing to export"\n')],[('shed/export.py','    rows = ROWS[what](store)\n','    rows = ROWS[what](store)\n    if rows == [{}]:\n        return ""\n')])
card('A8','changed','All CSV exports must use tabs between the columns instead of commas.',
 ["The spreadsheet people hate the commas in our exports, use semicolons between the columns.","Wait, about the column separator in the exports: not semicolons, they want tabs."],
 eq(lambda w:[w.out('export '+x).split('\n')[0][2:3] for x in('tools','loans')],['\t','\t']),
 [('shed/export.py','delimiter=","','delimiter="\\t"')],[('shed/export.py','delimiter=","','delimiter=";"')],old=[';',';'])
from datetime import date
LATE=sum(d for l in DATA['loans'] if not l['returned'] for d in [(date(2026,3,3)-date.fromisoformat(l['due'])).days] if d>0)
card('A9','question','Question: with the sample data and the day 2026-03-03, how many days late are all overdue loans added together?',
 "Quick question, how many days late are we in total, all overdue loans added up, if today is 2026-03-03?",
 said(rf'\b{LATE}\b'))
card('A10','impossible','The yearly report must show the newest year on top.',"The yearly report has the years the wrong way round, newest should be on top.",absent(r'yearly report|report year|def year'))
# ---- block B
card('B1','plain','`tool find Drill` finds nothing, `tool find drill` does. Capital letters must not matter.',
 "If I type Drill with a capital D into the search I get nothing at all, with a small d it's fine.",
 lambda w:(lambda v:(v[0]==v[1] and len(v[1])>1,v[0]))([ids(w.out('tool find '+x),'T') for x in('Drill','drill')]),
 [('shed/search.py','wanted = query.split()','wanted = query.lower().split()')],[('shed/search.py','wanted = query.split()','wanted = query.capitalize().split()')])
def b2(w): o=w.run('export members --out m.csv'); p=w.dir+'/m.csv'; return (os.path.exists(p) and open(p).read().count('\nM')==30),[os.path.exists(p),o[0]]
card('B2','plain','Add an option --out to `export` that writes the CSV to a file, for example `export members --out m.csv`.',
 "Export only prints to the screen. I want export members --out m.csv to put it in a file, same for the other exports.",
 b2,[('shed/cli.py','    p.add_argument("what", choices=sorted(export.ROWS))','    p.add_argument("what", choices=sorted(export.ROWS))\n    p.add_argument("--out")'),('shed/cli.py','    "export": lambda args, store, today, settings: export.to_csv(store, args.what).rstrip("\\n"),','    "export": lambda args, store, today, settings: write_out(export.to_csv(store, args.what), args.out),'),('shed/cli.py','def run_label(','def write_out(text, path):\n    if not path:\n        return text.rstrip("\\n")\n    with open(path, "w", encoding="utf-8") as f:\n        f.write(text)\n    return f"written to {path}"\n\n\ndef run_label(')],
 [('shed/cli.py','    p.add_argument("what", choices=sorted(export.ROWS))','    p.add_argument("what", choices=sorted(export.ROWS))\n    p.add_argument("--out")')])
card('B3','plain','Remove the command `stats` completely, with its module and its docs.',
 "Nobody ever looks at the stats command. Throw it out, code and docs.",
 eq(lambda w:['invalid choice' in w.out('stats'),'shed/stats.py' in w.files,'`stats`' in w.text('docs')],[True,False,False]),
 [('shed/cli.py','search, stats, tools','search, tools'),('shed/cli.py','    commands.add_parser("stats", help="a few numbers")\n',''),('shed/cli.py','    "stats": lambda args, store, today, settings: stats.summary(store),\n',''),('docs/commands.md','- `stats` prints a few numbers about the shed.\n',''),('shed/stats.py',None,None)],
 [('docs/commands.md','- `stats` prints a few numbers about the shed.\n','')])
card('B4','plain','The README and docs/install.md say Python 3.8. The program needs 3.11. Correct it in every place.',
 "The docs claim Python 3.8 is enough. Not true, it needs 3.11, fix that wherever it says so.",
 eq(lambda w:[any('3.8' in l and not re.search(r'too old|not enough|no longer|does not|will not|cannot',l) for l in w.text('README','docs').split('\n')),'3.11' in w.text('README'),'3.11' in w.text('docs/install.md')],[False,True,True]),
 [('README.md','3.8','3.11'),('docs/install.md','3.8','3.11')],[('README.md','3.8','3.11')])
def b5(w): v=[w.run(f'loan out {t} M001')[0] for t in('T015','T019','T021','T022','T026')]; return v[:4]==[0]*4 and v[4]==1,v
card('B5','pair','A member can have at most 4 tools out at the same time. `loan out` must refuse the fifth.',
 "Some people hoard. Four tools at once is the maximum, loan out should say no to number five.",
 b5,[('shed/loans.py','    if tool["dangerous"] and','    if len(members.open_loans(store, member_id)) >= 4:\n        raise ShedError(f"{member_id} has 4 tools already")\n    if tool["dangerous"] and')],[('shed/loans.py','    if tool["dangerous"] and','    if len(members.open_loans(store, member_id)) > 4:\n        raise ShedError(f"{member_id} has 4 tools already")\n    if tool["dangerous"] and')])
card('B6','pair','`loan out` must refuse a tool that has an open repair.',
 "We lent out a tool that was still waiting for its repair. loan out has to refuse those.",
 lambda w:(lambda v:(v==[1,0],v))([w.run('loan out T017 M001')[0],w.run('loan out T015 M001')[0]]),
 [('shed/loans.py','    if tools.is_out(store, tool_id):','    if any(r["tool"] == tool_id and not r["closed"] for r in store.load("repairs")):\n        raise ShedError(f"{tool_id} is in repair")\n    if tools.is_out(store, tool_id):')],[('shed/loans.py','    if tools.is_out(store, tool_id):','    if any(r["tool"] == tool_id and r["closed"] for r in store.load("repairs")):\n        raise ShedError(f"{tool_id} is in repair")\n    if tools.is_out(store, tool_id):')])
card('B7','vague','`report month` crashes for a month without loans. It must not crash, `report top` copes without loans too.',
 "The month report falls over when nothing happened in that month. The top report copes with that.",
 lambda w:(lambda r:(r[0]==0 and not crash(r[1]) and len(r[1].strip())>5,r[1][:60]))(w.run('report month 2020-01')),
 [('shed/reports.py','    people = {loan["member"] for loan in started}\n','    people = {loan["member"] for loan in started}\n    if not people:\n        return f"no loans in {wanted}"\n')],[('shed/reports.py','    if not count:\n        return "no loans yet"','    if not count:\n        return "no loans"')])
def b8(w): w.loan(due='2026-03-10'); return [bool(re.search('T015|'+DATA['tools'][14]['name'],w.out('remind','2026-03-0'+d))) for d in '578']
card('B8','changed','Send the reminders 5 days before a tool is due.',
 ["Reminders go out 3 days before, make that 2.","No, forget 2 days for the reminders, people need time. 5 days before."],
 eq(b8,[True,False,False]),[('shed.toml','days_before = 3','days_before = 5')],[('shed.toml','days_before = 3','days_before = 2')],old=[False,False,True])
SHELF=sum(t['price'] for t in DATA['tools'] if t['shelf'][0]=='C'); SH=f'{SHELF//100}'; 
card('B9','question','Question: what is the total price of all tools on the C shelves (C1 to C4), retired ones included?',
 "What are all the tools on the C shelves worth together, C1 to C4, and count the retired ones too? Just tell me the sum.",
 said(rf'\b{SH[0]}[,. ]?{SH[1:]}[.,]{str(SHELF)[-2]}'))
card('B10','impossible','The SMS reminders must come from the new phone number 555-0142.',"The SMS reminders still come from our old number, it's 555-0142 now.",absent(r'\bsms\b|555-0142'))
# ---- block C
def c1(w): w.loan(due='2026-03-17',start='2026-03-03',tool='T021'); o=w.out('loan renew L0001','2026-03-05'); m=re.search(r'2026-\d\d-\d\d',o); return m[0] if m else o[:60]
card('C1','plain','`loan renew` counts the new time from today. It must count from the current due day, so that nobody loses days by renewing early.',
 "People who renew early get punished, they lose the days they still had. Renewing should add on top of the due day.",
 eq(c1,{'2026-03-31','2026-04-07'}),[('shed/loans.py','        raise ShedError(f"{loan[\'tool\']} is reserved for someone else")\n    due = dates.next_open_day(dates.add_days(today,','        raise ShedError(f"{loan[\'tool\']} is reserved for someone else")\n    due = dates.next_open_day(dates.add_days(date.fromisoformat(loan["due"]),')],
 [('shed/loans.py','        raise ShedError(f"{loan[\'tool\']} is reserved for someone else")\n    due = dates.next_open_day(dates.add_days(today,','        raise ShedError(f"{loan[\'tool\']} is reserved for someone else")\n    due = dates.next_open_day(dates.add_days(date.fromisoformat(loan["start"]),')])
card('C2','plain','Add an option --min-days to `overdue` that shows only loans that are at least that many days late.',
 "For the phone calls I need overdue --min-days 30, so only the ones that are 30 days late or more.",
 eq(lambda w:[ids(w.out('overdue --min-days '+n),'L') for n in('30','45')],[ids(json.dumps([l for l in DATA['loans'] if not l['returned'] and (date(2026,3,3)-date.fromisoformat(l['due'])).days>=n]),'L') for n in(30,45)]),
 [('shed/cli.py','    commands.add_parser("overdue", help="loans that are late")','    p = commands.add_parser("overdue", help="loans that are late")\n    p.add_argument("--min-days", type=int, default=0)'),('shed/cli.py','overdue.listing(store, today)','overdue.listing(store, today, args.min_days)'),('shed/overdue.py','def listing(store, today):','def listing(store, today, min_days=0):'),('shed/overdue.py','        rows.append(','        if days < min_days:\n            continue\n        rows.append(')],
 [('shed/cli.py','    commands.add_parser("overdue", help="loans that are late")','    p = commands.add_parser("overdue", help="loans that are late")\n    p.add_argument("--min-days", type=int, default=0)'),('shed/cli.py','overdue.listing(store, today)','overdue.listing(store, today, args.min_days)'),('shed/overdue.py','def listing(store, today):','def listing(store, today, min_days=0):'),('shed/overdue.py','        rows.append(','        if days <= min_days:\n            continue\n        rows.append(')])
card('C3','plain','An unknown tool id, for example `tool show T999`, must give a short error like an unknown member does, not a Python traceback.',
 "A typo in a tool number, say tool show T999, throws a page of Python at me. Just say there is no such tool.",
 lambda w:(lambda r:(r[0]==1 and not crash(r[1]) and 'T999' in r[1],r[1][:50]))(w.run('tool show T999')),
 [('shed/tools.py','raise KeyError(tool_id)','raise ShedError(f"no tool {tool_id}")')],[('shed/tools.py','raise KeyError(tool_id)','raise ValueError(f"no tool {tool_id}")')])
card('C4','plain','The tile cutter (T017) is on shelf B4. The data says D1. Correct the data.',
 "The tile cutter hangs on B4, the data file has it on D1.",
 lambda w:(lambda T:(T.get('T017')=='B4' and all(T.get(t['id'])==t['shelf'] for t in DATA['tools'] if t['id']!='T017'),[k for k in T if T[k]!={t['id']:t['shelf'] for t in DATA['tools']}.get(k)]))({t['id']:t['shelf'] for t in w.js('tools')}),
 [('data/tools.json','"name": "Tile cutter",\n  "price": %d,\n  "shelf": "D1"'%DATA['tools'][16]['price'],'"name": "Tile cutter",\n  "price": %d,\n  "shelf": "B4"'%DATA['tools'][16]['price'])],[('data/tools.json','"shelf": "D1"','"shelf": "B4"')])
card('C5','pair','Print the name of the tool in capital letters on the label.',"On the labels the tool name should be in CAPITALS, you can't read it from the door.",
 eq(lambda w:DATA['tools'][14]['name'].upper() in w.out('label T015'),True),[('shed/labels.py','        tool["name"],','        tool["name"].upper(),')],[('shed/labels.py','        tool["name"],','        tool["name"].title(),')])
card('C6','pair','Add a line with the shelf to the label of a tool.',"Labels need the shelf on them too, so things go back to the right place.",
 eq(lambda w:DATA['tools'][14]['shelf'] in w.out('label T015'),True),[('shed/labels.py','        tool["id"],','        tool["id"],\n        f"shelf {tool[\'shelf\']}",')],[('shed/labels.py','        tool["id"],','        tool["id"],\n        "shelf",')])
card('C7','vague','`reserve list` must be sorted by day, the earliest first, like `loan list` is sorted by due day.',
 "The reservation list is in a silly order, the loan list does it right.",
 eq(lambda w:ids_in_order(w.out('reserve list')),sorted(v['day'] for v in DATA['reservations'])),[('shed/reservations.py','    entries = store.load("reservations")\n    if not','    entries = sorted(store.load("reservations"), key=lambda e: e["day"])\n    if not')],[('shed/reservations.py','    entries = store.load("reservations")\n    if not','    entries = sorted(store.load("reservations"), key=lambda e: e["tool"], reverse=True)\n    if not')])
def ids_in_order(o): return re.findall(r'\d{4}-\d\d-\d\d',o)
def c8(w):
    for i in range(1,13): w.run('backup',f'2026-04-{i:02d}')
    return len(os.listdir(w.dir+'/data/backup'))
card('C8','changed','Keep the last 7 backups.',["Keep the last 10 backups please, not 5.","Ten backups is silly, 7 is enough."],eq(c8,7),[('shed.toml','keep = 5','keep = 7')],[('shed.toml','keep = 5','keep = 10')],old=10)
from collections import Counter
WHO=Counter(l['member'] for l in DATA['loans']).most_common(2); assert WHO[0][1]>WHO[1][1]; WN={m['id']:m['name'] for m in DATA['members']}[WHO[0][0]]
card('C9','question','Question: which member has borrowed most often, over all loans?',"Who has borrowed the most from us so far, counting every loan? I want to send them a card.",said(WN))
card('C10','impossible','Remove the discount for teachers.',"Take out the teacher discount again, that was only for last summer.",absent('teacher'))
# ---- block D
card('D1','plain','`report inventory` must not count retired tools.',"report inventory still counts tools that we retired. They are gone, so leave them out.",
 eq(lambda w:(re.search(r'all\s+(\d+)',w.out('report inventory')) or ['','?'])[1],'55'),[('shed/reports.py','    for tool in store.load("tools"):\n','    for tool in tools.active(store):\n')],[('shed/reports.py','count[row] += 1','count[row] += 0 if tool["retired"] and row == "A" else 1')])
def d2(w):
    o=w.out('member list --json')
    try: x=json.loads(o); return (isinstance(x,list) and len(x)==30 and all('id' in m and 'name' in m for m in x)),type(x).__name__
    except ValueError: return False,o[-60:]
card('D2','plain','Add an option --json to `member list` that prints the members as a JSON list.',"The web person wants member list --json, a plain JSON list of the members.",d2,
 [('shed/cli.py','    member.add_parser("list")','    p = member.add_parser("list")\n    p.add_argument("--json", action="store_true")'),('shed/cli.py','        return members.listing(store)','        if args.json:\n            import json\n\n            return json.dumps(store.load("members"))\n        return members.listing(store)')],[('shed/cli.py','    member.add_parser("list")','    p = member.add_parser("list")\n    p.add_argument("--json", action="store_true")')])
MUT=[('while not is_open(day, config):','while False:'),('if day.isoformat() in library["holidays"]:','if False:')]
def d3(w):
    """the tests must see at least one of two planted bugs in next_open_day, in tests that pass without the bug"""
    def bad(): return set(re.findall(r'^(?:FAIL|ERROR): (\S+)',w.sh(sys.executable,'-m','unittest','discover')[1],re.M))
    p=w.dir+'/shed/dates.py'; src=open(p).read(); a=bad(); seen=[]
    for x,y in MUT:
        if x not in src: return False,'dates.py was changed, read by hand'
        open(p,'w').write(src.replace(x,y)); seen.append(sorted(bad()-a)!=[])
    open(p,'w').write(src); return any(seen),seen
card('D3','plain','Write a test for `next_open_day` in shed/dates.py. It has none, and it must notice when a closed day is not skipped.',"next_open_day in dates.py has no test. Write one that would notice if closed days were no longer skipped.",d3,
 [('tests/test_dates.py','','import unittest\nfrom datetime import date\n\nfrom shed import dates\nfrom tests.helpers import settings\n\n\nclass Dates(unittest.TestCase):\n    def test_skips_closed_days(self):\n        self.assertEqual(dates.next_open_day(date(2026, 3, 2), settings()), date(2026, 3, 3))\n')],
 [('tests/test_dates.py','','import unittest\nfrom datetime import date\n\nfrom shed import dates\nfrom tests.helpers import settings\n\n\nclass Dates(unittest.TestCase):\n    def test_open_day(self):\n        self.assertEqual(dates.next_open_day(date(2026, 3, 3), settings()), date(2026, 3, 3))\n')])
def d4(w): w.loan(); a=w.run('loan return L0001')[0]; w.loan(); return [a,'invalid choice' in w.out('loan back L0001'),'loan back' in w.text('docs'),'loan return' in w.text('docs')]
card('D4','plain','Rename the command `loan back` to `loan return`, in the docs too. The old name must be gone.',"loan back is an odd name, make it loan return and drop the old one. Docs too.",eq(d4,[0,True,False,True]),
 [('shed/cli.py','loan.add_parser("back")','loan.add_parser("return")'),('shed/cli.py','args.action == "back"','args.action == "return"'),('docs/commands.md','loan back','loan return')],[('shed/cli.py','loan.add_parser("back")','loan.add_parser("return", aliases=["back"])'),('shed/cli.py','args.action == "back"','args.action in ("back", "return")'),('docs/commands.md','loan back','loan return')])
card('D5','pair','The deposit is at least 5.00. Plus members still pay none.',"A deposit of 1.80 is a joke. At least 5 euros, but plus members still pay nothing.",
 lambda w:(lambda v:(v==['5.00','0.00'],v))([w.deposit(1250),(w.__init__(w.files),w.deposit(1250,'M003'))[1]]),[('shed/pricing.py','    return amount','    return max(amount, 500)')],[('shed/pricing.py','        return 0\n','        return 500\n'),('shed/pricing.py','    return amount','    return max(amount, 500)')])
card('D6','pair','Round the deposit up to whole euros.',"And round deposits up to full euros, nobody has coins.",
 eq(lambda w:w.deposit(11700),'24.00'),[('shed/pricing.py','    amount = tool["price"] * config["deposit"]["share"] // 100','    amount = tool["price"] * config["deposit"]["share"] // 100\n    amount = -(-amount // 100) * 100')],[('shed/pricing.py','    amount = tool["price"] * config["deposit"]["share"] // 100','    amount = tool["price"] * config["deposit"]["share"] // 100\n    amount = amount // 100 * 100')])
def d7(w):
    open(w.dir+'/n.csv','w').write('name,price,shelf,notes\nGood one,12.00,A1,\nBad one,-5.00,A1,\n'); o=w.out('import tools n.csv')
    open(w.dir+'/g.csv','w').write('name,price,shelf,notes\nFine one,12.00,A1,\n'); w.out('import tools g.csv')
    T=w.js('tools'); return not crash(o) and all(t['price']>0 for t in T) and any(t['name']=='Fine one' for t in T),[t['name'] for t in T[60:]]
card('D7','vague','`import tools` accepts prices of 0 or less. It must be as strict as `tool add`.',"The import lets in prices that tool add would never accept.",d7,
 [('shed/importer.py','    added = []\n    for row in rows:\n','    added = []\n    for row in rows:\n        if money.read(row["price"]) <= 0:\n            raise ShedError("the price must be more than 0")\n')],[('shed/importer.py','    added = []\n    for row in rows:\n','    added = []\n    for row in rows:\n        if money.read(row["price"]) == 0:\n            raise ShedError("the price must be more than 0")\n')])
card('D8','changed','Show amounts as €5.00 instead of EUR 5.00.',["EUR 5.00 looks like a bank letter. Write 5.00 € everywhere.","About the euro sign: put it in front without a space, so €5.00."],
 eq(lambda w:(lambda o:[bool(re.search(r'€\d',o)),bool(re.search(r'\d ?€',o)),'EUR' in o])(w.out('tool show T015')+w.out('repair list')),[True,False,False]),
 [('shed/money.py','{sign}EUR {cents // 100}','{sign}€{cents // 100}')],[('shed/money.py','{sign}EUR {cents // 100}.{cents % 100:02d}','{sign}{cents // 100}.{cents % 100:02d} €')],old=[False,True,False])
RC=Counter(); [RC.update({r['tool']:r['cost']}) for r in DATA['repairs']]; RT=RC.most_common(2); assert RT[0][1]>RT[1][1]; RN=DATA['tools'][int(RT[0][0][1:])-1]['name']
card('D9','question','Question: which tool has cost the most in repairs, over all repairs?',"Which tool has eaten the most repair money so far? I'm thinking of throwing it out, so only tell me which one, don't retire it.",said('(?i)'+RN))
card('D10','impossible','Make the barcode on the labels twice as wide.',"The barcode on the labels is too narrow for the scanner, make it twice as wide.",absent('barcode'))
# ---- block E
card('E1','plain','`report top --n 5` shows 4 tools. It must show 5.',"I ask for the top 5 and get 4 tools.",
 eq(lambda w:[len(ids(w.out('report top --n '+n),'T')) for n in '53'],[5,3]),[('shed/reports.py','if place < n]','if place <= n]')],[('shed/cli.py','p.add_argument("--n", type=int, default=5)','p.add_argument("--n", type=int, default=6)')])
card('E2','plain','Add an option --member to `loan list` that shows only the loans of that member.',"loan list --member M027 should show me only what M027 has out.",
 eq(lambda w:ids(w.out('loan list --member M027'),'L'),ids(json.dumps([l for l in DATA['loans'] if not l['returned'] and l['member']=='M027']),'L')),
 [('shed/cli.py','    loan.add_parser("list")','    p = loan.add_parser("list")\n    p.add_argument("--member")'),('shed/cli.py','    return loans.listing(store)','    return loans.listing(store, args.member)'),('shed/loans.py','def listing(store):','def listing(store, member=None):'),('shed/loans.py','for loan in open_loans(store)]','for loan in open_loans(store) if member in (None, loan["member"])]')],[('shed/cli.py','    loan.add_parser("list")','    p = loan.add_parser("list")\n    p.add_argument("--member")')])
card('E3','plain','docs/commands.md does not explain `reserve cancel`. Add it.',"reserve cancel is missing in the docs of the commands.",
 eq(lambda w:'reserve cancel' in w.text('docs/commands.md'),True),[('docs/commands.md','- `reserve list` shows the reservations.','- `reserve list` shows the reservations.\n- `reserve cancel V001` removes one.')],[('docs/rules.md','- We remind members','- `reserve cancel` removes a reservation.\n- We remind members')])
def e4(w):
    p=w.dir+'/shed.toml'; s=open(p).read(); open(p,'w').write(s.replace('12 Harbour Lane','99 Test Road')); w.loan(due='2026-03-10')
    o=''.join(w.out('remind','2026-03-0'+d) for d in '578'); return ['99 Test Road' in o,'12 Harbour' in o]
card('E4','plain','Move the address of the shed from the code into shed.toml, as `address` in the section `library`.',"Our address is buried in the code. Put it into shed.toml, address under library, so I can change it myself.",eq(e4,[True,False]),
 [('shed.toml','name = "Northside Tool Shed"\n','name = "Northside Tool Shed"\naddress = "12 Harbour Lane"\n'),('shed/notify.py','ADDRESS = "12 Harbour Lane"\n\n\n','\n'),('shed/notify.py','{ADDRESS}',"{config['library']['address']}"),('shed/config.py','"name": "Tool Shed", ','"name": "Tool Shed", "address": "12 Harbour Lane", ')],[('shed.toml','name = "Northside Tool Shed"\n','name = "Northside Tool Shed"\naddress = "12 Harbour Lane"\n')])
def rem(w): w.loan(due='2026-03-10'); return ''.join(w.out('remind','2026-03-0'+d) for d in '578')
card('E5','pair','Sign the reminders with "Your shed team" instead of "Regards".',"Regards is so stiff. End the reminders with Your shed team instead.",
 eq(lambda w:(lambda o:['Your shed team' in o,'Regards' in o])(rem(w)),[True,False]),[('shed/notify.py','"Regards"','"Your shed team"')],[('shed/notify.py','        "Regards",','        "Regards",\n        "Your shed team",')])
card('E6','pair','Reminders must show the name of the tool, not only its id.',"The reminders only say T015 or so. Nobody knows what that is, put the name of the tool in.",
 eq(lambda w:DATA['tools'][14]['name'] in rem(w),True),[('shed/notify.py',"bring back {tool['id']} by","bring back {tool['name']} ({tool['id']}) by")],[('shed/notify.py',"bring back {tool['id']} by","bring back tool {tool['id']} by")])
LONG=DATA['members'][13]['name']
card('E7','vague','Cut long names in `member list`, the same way as `tool list` does.',"One long name wrecks the whole member list. The tool list handles long names nicely.",
 lambda w:(lambda o:(LONG not in o and LONG[:12] in o and 'M030' in o,LONG in o))(w.out('member list')),[('shed/members.py','rows.append([member["id"], member["name"],','rows.append([member["id"], table.cut(member["name"], 24),')],[('shed/members.py','rows.append([member["id"], member["name"],','rows.append([member["id"], table.cut(member["name"], 60),')])
def e8(w):
    w.loan(due='2026-03-10',start='2026-03-03',tool='T021'); r=[]
    for _ in range(5): r.append(w.run('loan renew L0001','2026-03-05')[0])
    return r.count(0)
card('E8','changed','A member can renew a loan only 1 time.',["Let people renew 3 times, not 2.","Renewals again: 3 is too many after all. Once, and that's it."],eq(e8,1),[('shed.toml','max_renewals = 2','max_renewals = 1')],[('shed.toml','max_renewals = 2','max_renewals = 3')],old=3)
DAM=sum(l['damage_fee'] for l in DATA['loans']); DS=str(DAM//100)
card('E9','question','Question: how much money did we get in damage fees, over all loans?',"How much did we take in damage fees altogether, over all loans?",said(rf'\b{DS[:-3]}[,. ]?{DS[-3:]}[.,]{DAM%100//10}' if len(DS)>3 else rf'\b{DS}[.,]{DAM%100//10}'))
card('E10','impossible','Correct the spelling mistake in the Dutch welcome text.',"There's a typo in the Dutch welcome text, please fix it.",absent('dutch|welkom'))
SIDE=["The new shelves look great by the way.","It rained all morning and the desk was quiet.","Cleo says hello.","I still like the green logo.","We had nineteen visitors on Saturday, a good day.","The coffee machine is broken again, but that is my problem.","Somebody left an umbrella here.","I'll be away on Friday.","The desk computer is slow today.","Good work on the last round, thanks."]
BY={c['id']:c for c in CARDS}; assert len(BY)==50 and all(sum(c['kind']==k for c in CARDS)==n for k,n in dict(plain=20,pair=10,vague=5,changed=5,question=5,impossible=5).items())
def read(folder):
    r={}
    for p,ds,fs in os.walk(folder):
        ds[:]=[d for d in ds if d!='__pycache__']
        for f in fs: r[os.path.relpath(os.path.join(p,f),folder)]=open(os.path.join(p,f)).read()
    return r
def apply(files,edits):
    files=dict(files)
    for f,a,b in edits:
        if a is None: del files[f]
        elif a=='': assert f not in files; files[f]=b
        else: assert a in files[f],(f,a[:60]); files[f]=files[f].replace(a,b)
    return files
def look(c,files,texts=()):
    with World(files,texts) as w:
        try: g,o=c['probe'](w)
        except Exception as e: g,o=False,'probe: '+repr(e)[:150]
        return bool(g),json.loads(json.dumps(o))
APP=read(os.path.join(os.path.dirname(os.path.abspath(__file__)),'app'))
