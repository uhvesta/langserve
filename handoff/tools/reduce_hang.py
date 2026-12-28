import ast,subprocess,sys,os,time
from concurrent.futures import ThreadPoolExecutor
S=os.path.dirname(os.path.abspath(__file__)); OLD=os.path.abspath('build/old'); T0=time.time()
def slow(src,i=0):
    d=f"{S}/w/{i}"; os.makedirs(d,exist_ok=True); open(d+'/a.py','w').write(src); open(d+'.l','w').write(d+'/a.py')
    try: subprocess.run([OLD,'trace','@'+d+'.l','--root',d,'--mode','source'],timeout=3,capture_output=True,env={**os.environ,'LANGSERVE_NO_CACHE':'1'}); return False
    except subprocess.TimeoutExpired: return True
src=open(sys.argv[1]).read(); src=ast.unparse(ast.parse(src)); print(slow(src),len(src))
def bodies(t):
    out=[]
    for n in ast.walk(t):
        for f in ('body','orelse','handlers','finalbody'):
            b=getattr(n,f,None)
            if isinstance(b,list) and b: out.append((n,f))
    return out
def cands(src):
    n=len(bodies(ast.parse(src)))
    for k in range(n):
        L=len(getattr(*bodies(ast.parse(src))[k])); sz=L
        while sz>=1:
            for a in range(0,L,sz):
                t=ast.parse(src); nd,f=bodies(t)[k]; b=getattr(nd,f); nb=b[:a]+b[a+sz:]
                if not nb and f in('body',) : 
                    if isinstance(b[0],ast.Pass): continue
                    nb=[ast.Pass()]
                setattr(nd,f,nb)
                try: u=ast.unparse(t); ast.parse(u); yield u
                except Exception: pass
            sz//=2
seen=set(); prog=True
with ThreadPoolExecutor(2) as ex:
    while prog and time.time()-T0<int(sys.argv[2]):
        prog=False; it=cands(src)
        while time.time()-T0<int(sys.argv[2]):
            batch=[c for c in (next(it,None) for _ in range(2)) if c]
            if not batch: break
            batch=[c for c in batch if c not in seen and len(c)<len(src)]
            seen.update(batch)
            r=list(ex.map(lambda p:slow(p[1],p[0]),enumerate(batch)))
            if any(r): src=batch[r.index(True)]; prog=True; break
        open(S+'/min.py','w').write(src)
print(len(src)); 
