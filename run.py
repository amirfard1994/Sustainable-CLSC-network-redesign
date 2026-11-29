import sys, time, json; sys.path.insert(0,'/home/claude/work')
from loader import load; from model import build, solve, report
D='/home/claude/data/Data - Copy/'
BETAS=[0,25,50,75,100,125,150,200,300,500,1e3,1e4,1e5,1e6,1e7]
insts=[int(i) for i in sys.argv[1].split(',')]; out=sys.argv[2]
done=set()
try:
    for l in open(out): d=json.loads(l); done.add((d['inst'],d['beta']))
except FileNotFoundError: pass
for i in insts:
    P=load(D+f'T{i}.xlsx')
    for b in BETAS:
        if (i,b) in done: continue
        m=build(P,b); t=time.time(); res=solve(m,300); el=time.time()-t
        rp=report(P,m,res) if res.x is not None else dict(status=res.status,msg=res.message)
        rp.update(inst=i,beta=b,time=el,demand=float(P['q_k'].sum()))
        rp={k:(float(v) if hasattr(v,'__float__') and not isinstance(v,str) else v) for k,v in rp.items()}
        with open(out,'a') as f: f.write(json.dumps(rp)+'\n')
