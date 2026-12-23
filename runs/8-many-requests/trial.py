"""Runs the trial. python3 trial.py OUT [first|trial|large]"""
import os,sys
sys.dont_write_bytecode=True; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from rig import run
from make import session,PLAN
from large import PLAN_LARGE
H,N,O='claude-haiku-5-5','claude-sonnet-5-6','claude-opus-5-6'; B=[i for i in PLAN if i[0]=='B']
first=[session('alone',['B8'],'B8',H)]
trial=[session('dump50',PLAN,s,m) for s in(1,2) for m in(H,N,O)]+[session('alone',[i],i,H) for i in B]+[session('agents50',PLAN,1,m) for m in(H,N,O)]+[session('turns50',PLAN,1,N)]
large=[dict(session('dump50',PLAN_LARGE,s,m),id=f"{m.split('-')[1]}.dump50L.{s}") for s in(1,2) for m in(H,N,O)]
for s in large: s['meta']['arm']='dump50L'
if __name__=='__main__': run(dict(first=first,trial=trial,large=large)[sys.argv[2]],sys.argv[1],parallel=3)
