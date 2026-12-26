"""ui.py [every N] [code|name filter] : our check against tests/ui. -v shows samples; -f false positives; -m CODE missed samples"""
import sys,os,json,subprocess,collections,random,re,time
from concurrent.futures import ThreadPoolExecutor
S=os.environ['PARITY']; meta=json.load(open(f'{S}/ui.json'))
import argparse
ap=argparse.ArgumentParser(); ap.add_argument('-n',type=int,default=8); ap.add_argument('-o',type=int,default=0); ap.add_argument('-c'); ap.add_argument('-p'); ap.add_argument('-f',type=int,default=12); ap.add_argument('-m',type=int,default=0); ap.add_argument('-w',type=int,default=0); ap.add_argument('-j',type=int,default=2); ap.add_argument('-t',type=int,default=40)
a=ap.parse_args()
names=sorted(meta); names=[n for i,n in enumerate(names) if i%a.n==a.o%a.n]
if a.c: names=[n for n in names if any(e[1]==a.c for e in meta[n]['errs'])]
if a.p: names=[n for n in names if re.search(a.p,n)]
env={**os.environ,'LANGSERVE_NO_CACHE':'1'}
def run(n):
    try: r=subprocess.run([os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')+'/build/langserve','--root',f'{S}/ui/{n}','check'],capture_output=True,text=True,timeout=10,env=env,errors='replace')
    except subprocess.TimeoutExpired: return n,'timeout',[]
    out=[]
    for l in r.stdout.split('\n'):
        m=re.match(r'main\.rs:(\d+):(\d+): (error|warning): (.*?)(?: \[([\w-]+)\])?$',l)
        if m: out.append((int(m[1]),m[3],m[4],m[5]))
    bad='crash' if r.returncode not in(0,1) or 'trap' in r.stderr else ''
    return n,bad,out
t0=time.time()
with ThreadPoolExecutor(a.j) as ex: res=list(ex.map(run,names))
dt=time.time()-t0
tot=collections.Counter(); hit=collections.Counter(); fp=[]; missed=[]; wrong=[]; crash=[(n,b) for n,b,_ in res if b]; npass=nstable=fps=0; nerr=nright=0
for n,b,out in res:
    m=meta[n]; errs=[o for o in out if o[1]=='error']
    if m['kind']=='pass':
        npass+=1; st=not m['features']; nstable+=st
        if errs: fp.append((not st,n,errs)); fps+=st
    else:
        lines={}
        for e in m['errs']: lines.setdefault(e[0],set()).add(e[1])
        src=None
        for o in errs:
            nerr+=1
            if o[0] in lines: nright+=1
            else: wrong.append((n,o))
        got={o[0] for o in errs}
        for ln,cs in lines.items():
            for c in cs:
                tot[c]+=1
                if ln in got: hit[c]+=1
                else: missed.append((c,n,ln,next(e[2] for e in m['errs'] if e[0]==ln and e[1]==c)))
def line(n,ln):
    L=open(f'{S}/ui/{n}/main.rs',encoding='utf8',errors='replace').read().split('\n'); return L[ln-1].strip()[:110] if 0<ln<=len(L) else ''
print(f'{len(res)} files {dt:.1f}s; pass: {npass} files, {len(fp)} with false errors ({fps} of {nstable} without features); fail: {sum(hit.values())}/{sum(tot.values())} expected errors = {100*sum(hit.values())/max(1,sum(tot.values())):.1f}%; our errors in failing files on an expected line: {nright}/{nerr}; crashes {len(crash)}')
coded=sum(v for k,v in tot.items() if k!='-'); print('with a code: %d/%d = %.1f%%'%(sum(v for k,v in hit.items() if k!='-'),coded,100*sum(v for k,v in hit.items() if k!='-')/max(1,coded)))
print('  '.join(f'{k} {hit[k]}/{v}' for k,v in tot.most_common(a.t)))
for c in crash[:10]: print('CRASH',c)
random.seed(3)
for st,n,errs in sorted(fp)[:a.f] if a.f<30 else sorted(fp)[:a.f]: 
    print('FP',n,'(feature)' if st else ''); [print(f'     {o[0]}: {o[2]} | {line(n,o[0])}') for o in errs[:2]]
if a.w: [print('WRONG',n,o[0],o[2],'|',line(n,o[0]),'| want',[(e[0],e[1]) for e in meta[n]['errs']][:4]) for n,o in random.sample(wrong,min(a.w,len(wrong)))]
if a.m:
    ms=[m for m in missed if (not a.c or m[0]==a.c)]; [print(f'MISS {c} {n}:{ln} {msg}\n        {line(n,ln)}') for c,n,ln,msg in random.sample(ms,min(a.m,len(ms)))]
