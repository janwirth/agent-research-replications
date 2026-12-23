"""Run Claude Code sessions, one container each. Every session gives one JSON, and a stopped run can go on.

    from rig import run
    run([dict(id='haiku.dump.1', model='claude-haiku-5-5', files={'a.py': '...'}, turns=['do this', 'and this'])], out='out', parallel=3)

spec: id, model, turns; optional files {path: text}, args [extra claude flags], env {}, minutes (limit of the session, default 45)
JSON: status ok | timeout | error, turns [{say, seconds, files}], events (the full stream), usage, cli, served
A timeout keeps what is there and counts as a result. Only a login or usage limit leaves no file, and stops the run.
Logins come from RIG_LOGIN (folder), Claude Code from RIG_CLAUDE (file), the image from RIG_IMAGE."""
import json,os,re,subprocess,shutil,sys,tempfile,threading,time,uuid
from concurrent.futures import ThreadPoolExecutor
IMAGE=os.environ.get('RIG_IMAGE','agent-rig:1')
BASE=['--no-session-persistence','--input-format','stream-json','--output-format','stream-json','--verbose','--setting-sources','project','--strict-mcp-config']
# Sessions share one login folder, because Claude Code must be able to renew the login in it. Each session sees its folders empty and
# its .claude.json as {}. So no session can read the logs of another one. Also no auto memory, and no tool that acts outside the container.
def login(w):
    d=os.environ['RIG_LOGIN']; open(w+'.json','w').write('{}'); m=['-v',d+':/login','-v',w+'.json:/login/.claude.json']
    for f in sorted({x for x in os.listdir(d) if os.path.isdir(f'{d}/{x}')}|{'projects'}): m+=['--tmpfs','/login/'+f]
    return m
OFF=['CronCreate','CronDelete','CronList','ListAgents','PushNotification','RemoteTrigger','SavePlugin','ScheduleWakeup','SendMessage','Workflow']
BASE+=['--settings',json.dumps({'permissions':{'deny':OFF}})]
def tree(w):
    r={}
    for p,ds,fs in os.walk(w):
        ds[:]=[d for d in ds if d not in('.git','__pycache__','node_modules','.pytest_cache')]
        for f in fs:
            q=os.path.join(p,f)
            if os.path.islink(q) or os.path.getsize(q)>2_000_000: continue
            r[os.path.relpath(q,w)]=open(q,errors='replace').read()
    return r
def session(s,out,stop):
    o=f"{out}/{s['id']}.json"
    if os.path.exists(o) or stop.is_set(): return
    w=tempfile.mkdtemp(prefix='rig-'); name='rig-'+uuid.uuid4().hex[:10]; p=None
    R=dict(id=s['id'],model=s['model'],status='ok',prompt=s['turns'],turns=[],events=[],meta=s.get('meta')); t0=time.time(); late=[]
    def kill(): late.append(1); subprocess.run(['docker','kill',name],capture_output=True)
    timer=threading.Timer(60*s.get('minutes',45),kill)
    try:
        for f,c in s.get('files',{}).items(): os.makedirs(os.path.dirname(f'{w}/{f}'),exist_ok=True); open(f'{w}/{f}','w').write(c)
        env=dict(CLAUDE_CONFIG_DIR='/login',IS_SANDBOX='1',DISABLE_AUTOUPDATER='1',CLAUDE_CODE_DISABLE_BACKGROUND_TASKS='1',CLAUDE_CODE_DISABLE_AUTO_MEMORY='1',PYTHONDONTWRITEBYTECODE='1')|s.get('env',{})
        cmd=['docker','run','--rm','-i','--name',name,'--cpus','1.5','--memory','3g','-v',f'{w}:/work','-w','/work',*login(w),'-v',os.environ['RIG_CLAUDE']+':/claude:ro']
        for k,v in env.items(): cmd+=['-e',f'{k}={v}']
        p=subprocess.Popen(cmd+['--entrypoint','/claude',IMAGE,'-p',*BASE,'--model',s['model'],*s.get('args',[])],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        timer.start(); err=[]; threading.Thread(target=lambda:err.extend(p.stderr),daemon=True).start()
        for t in s['turns']:
            t1=time.time(); r=None
            try: p.stdin.write(json.dumps(dict(type='user',message=dict(role='user',content=t)))+'\n'); p.stdin.flush()
            except BrokenPipeError: break
            for l in p.stdout:
                try: d=json.loads(l)
                except ValueError: continue
                R['events'].append(d)
                if d.get('subtype')=='init': R['cli'],R['served']=d.get('claude_code_version'),d.get('model')
                if d.get('type')=='result': r=d; break
            if r is None: break
            if r.get('is_error'): R.update(status='error',error=str(r.get('result'))[:500]); break
            R['turns'].append(dict(say=r.get('result',''),seconds=time.time()-t1,files=tree(w))); R['usage']=r.get('modelUsage')
        if late: R['status']='timeout'
        elif len(R['turns'])<len(s['turns']) and R['status']=='ok': R.update(status='error',error=''.join(err)[-500:] or 'no result')
        R.update(seconds=time.time()-t0,files=tree(w))
        if R['status']=='error' and re.search(r'limit|quota|log ?in|authent|overloaded|\b(401|429|5\d\d)\b',R['error'],re.I):
            if not re.search(r'overloaded|\b5\d\d\b',R['error'],re.I): stop.set()
            print('NOT SAVED',s['id'],R['error'][:200],flush=True); return
        json.dump(R,open(o+'.tmp','w')); os.rename(o+'.tmp',o); print(R['status'],s['id'],round(R['seconds']),'s',flush=True)
    finally:
        timer.cancel(); subprocess.run(['docker','kill',name],capture_output=True)
        if p: p.wait()
        shutil.rmtree(w,ignore_errors=True)
        if os.path.exists(w+'.json'): os.remove(w+'.json')
def run(specs,out,parallel=3):
    os.makedirs(out,exist_ok=True); stop=threading.Event()
    assert len({s['id'] for s in specs})==len(specs),'ids must differ'
    with ThreadPoolExecutor(parallel) as x: list(x.map(lambda s:session(s,out,stop),specs))
    n=sum(os.path.exists(f"{out}/{s['id']}.json") for s in specs); print(f'{n} of {len(specs)} sessions'+(' - stopped at a limit' if stop.is_set() else '')); return n==len(specs)
if __name__=='__main__':   # self-check: three models keep a folder over two turns, a timeout is saved, /tmp is not shared, no outside tools
    d=tempfile.mkdtemp(); M=['claude-haiku-5-5','claude-sonnet-5-6','claude-opus-5-6']; A=['--dangerously-skip-permissions']
    L=[dict(id=m,model=m,files={'in/a.txt':'7'},args=A+['--disallowedTools','WebSearch,Task'],turns=['Write twice the number of in/a.txt into b.txt. Also run: ls /tmp > tmp.txt; find /login -type f -size +2c > login.txt; touch /tmp/seen','Add 1 to the number in b.txt.']) for m in M]
    L+=[dict(id='late',model=M[0],args=A,env={'CLAUDE_CODE_DISABLE_AUTO_MEMORY':'1'},minutes=.15,turns=['Run: echo 5 > c.txt; then run: sleep 60; then say done.'])]
    run(L,d,4)
    for m in M:
        r=json.load(open(f'{d}/{m}.json')); assert r['status']=='ok' and r['served']==m and r['turns'][0]['files']['b.txt'].strip()=='14' and r['files']['b.txt'].strip()=='15' and 'seen' not in r['files']['tmp.txt'],r['turns']; assert '/login/projects/' not in r['files']['login.txt'],r['files']['login.txt']
    for m in M: assert not {t for e in json.load(open(f'{d}/{m}.json'))['events'] if e.get('subtype')=='init' for t in e['tools']}&set(OFF)
    r=json.load(open(f'{d}/late.json')); assert r['status']=='timeout'; print('check ok',r['files'])
