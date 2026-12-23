"""Makes the sample data of the app. Fixed seed, all names invented."""
import json,random,sys
from datetime import date,timedelta as D
sys.path.insert(0,'app'); from shed import config,dates
C=config.load('app'); r=random.Random(8); out='app/data/'
N="""Cordless drill|Hammer drill|Belt sander|Orbital sander|Angle grinder!|Circular saw!|Jigsaw|Table saw!|Chainsaw!|Reciprocating saw!|Hand plane|Chisel set|Socket set|Torque wrench|Pipe wrench|Bolt cutter|Tile cutter|Wet tile saw!|Step ladder|Extension ladder 7 m|Roof ladder with hooks and padded feet|Work platform|Paint sprayer|Heat gun|Wallpaper steamer|Floor sander|Edge sander|Nail gun!|Staple gun|Rivet gun|Soldering iron|Multimeter|Cable detector|Laser level|Spirit level 180 cm|Measuring wheel|Hedge trimmer!|Lawn mower|Leaf blower|Garden shredder!|Wheelbarrow|Post hole digger|Pressure washer|Wet vacuum|Concrete mixer|Demolition hammer|Plaster mixer|Router table!|Workbench|Clamp set|Glue press|Sash clamp pair|Moisture meter|Endoscope camera|Generator 2 kW|Extension cable 50 m|Site lamp|Hand truck|Piano dolly|Car ramp pair""".split('\n')[0].split('|')
notes=['','','','new blade in 2025','case is cracked','manual inside the box','needs two people','charger in the drawer','hangs behind the door','check the oil first']
T=[]
for i,n in enumerate(N,1):
    T.append(dict(id=f'T{i:03d}',name=n.rstrip('!'),price=r.randint(9,390)*100+r.choice([0,50,90,95]),shelf=r.choice('ABCDE')+str(r.randint(1,4)),notes=r.choice(notes),dangerous=n.endswith('!'),retired=False))
for i in (9,24,30,47,51): T[i-1]['retired']=True
T[16].update(shelf='D1'); T[33].update(shelf='D1')
F='Ada Bo Cleo Dov Edda Finn Gus Hedda Ivo June Kai Lena Milo Nora Otto Pia Quin Rosa Sven Tilda Uwe Vera Wim Xenia Yara Zeno Alma Bruno Cora Dirk'.split()
L='Abel Brandt Corr Dahl Eklund Falk Gamble Hurst Iversen Juhl Kern Lund Marsh Nyberg Olsen Petri Quist Rask Stead Thorn Ulrich Vance Wolff Xander Yates Zorn Ames Beck Crane Doyle'.split()
r.shuffle(L); M=[dict(id=f'M{i:03d}',name=f'{a} {b}',category=r.choice(['basic']*5+['plus']*2+['junior']*2),since=(date(2023,1,3)+D(r.randint(0,700))).isoformat(),blocked=False) for i,(a,b) in enumerate(zip(F,L),1)]
M[21]['blocked']=True; M[13].update(name='Nora Elisabeth van der Lindenbergh-Marsh',category='basic'); M[0]['category']='basic'; M[1]['category']='junior'; M[2]['category']='plus'
busy={}; Ls=[]; day=date(2025,3,4)
while day<date(2026,2,28):
    if dates.is_open(day,C):
        for _ in range(r.choice([0,1,1,2,2])):
            t=r.choice(T); m=r.choice(M[4:]+[M[11]]*6)
            if t['retired'] and day>date(2025,8,1) or busy.get(t['id'],day)>day or (t['dangerous'] and m['category']=='junior') or m['blocked']: continue
            due=dates.next_open_day(day+D(14),C); back=dates.next_open_day(day+D(r.choice([2,5,7,9,12,13,14,15,18,22,30])),C)
            if t['id'] in ('T015','T017','T019','T021','T022','T026','T055') and day>date(2026,1,20) : continue
            late=max(0,(back-due).days); dam=t['price']*40//100 if r.random()<.05 else 0
            forgot=r.random()<.25 and day>date(2025,11,20) and t['id'] not in ('T015','T017','T019','T021','T022','T026','T055')
            op=back>date(2026,3,2) or forgot
            busy[t['id']]=date(2027,1,1) if op else back
            Ls.append(dict(id=f'L{len(Ls)+1:04d}',tool=t['id'],member=m['id'],start=day.isoformat(),due=due.isoformat(),returned=None if op else back.isoformat(),renewals=0,late_fee=0 if op else late*50,damage_fee=0 if op else dam))
    day+=D(1)
free=[t['id'] for t in T if busy.get(t['id'],day)<=date(2026,3,1) and not t['retired'] and not t['dangerous']]
V=[]
for d in ['2026-03-21','2026-03-07','2026-04-11','2026-03-28','2026-03-14','2026-05-02','2026-03-17']:
    V.append(dict(id=f'V{len(V)+1:03d}',tool=free[len(V)],member=r.choice(M[5:20])['id'],day=d))
W=['new cable','new switch','sharpen the blade','replace the belt','new battery','tighten the frame','clean the motor','new handle']; Q=[]
for i in range(26):
    d=date(2025,4,1)+D(i*12); t=r.choice([x for x in T if not x['retired'] and x['id'] not in [v['tool'] for v in V]]+[T[42]]*8)['id']
    Q.append(dict(id=f'R{i+1:03d}',tool=t,what=r.choice(W),cost=r.randint(4,60)*100+r.choice([0,50]),opened=d.isoformat(),closed=(d+D(r.randint(2,11))).isoformat()))
Q[-1]['closed']=None; Q[-1]['tool']='T017'; Q[-2]['closed']=None; Q[-2]['tool']='T055'
for n,x in dict(tools=T,members=M,loans=Ls,reservations=V,repairs=Q).items(): open(out+n+'.json','w').write(json.dumps(x,indent=1,ensure_ascii=False)+'\n')
print(len(T),len(M),len(Ls),sum(not l['returned'] for l in Ls),free)
