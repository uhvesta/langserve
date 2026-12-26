# javac's definition of every use and type of every variable against ours.
#   E="--add-exports jdk.compiler/com.sun.tools.javac.{api,code,tree,util,comp,file}=ALL-UNNAMED"  (one flag a package)
#   javac $E -d cls Oracle.java; java $E -cp cls Oracle ORACLE_OUT ARGFILE
#   ARGFILE: javac options and source files, one a line. ORACLE_OUT is worth keeping: javac runs once.
#   langserve trace PATH_PART --root REPO > TRACE; python3 -I compare.py ORACLE_OUT TRACE [none|diff|type|ntype N]
# cmp.py ORACLE_OUT TRACE_OUT [show KIND N]: every use javac attributed against ours.
import sys,re,collections
ora,tr=sys.argv[1:3]; show=sys.argv[3] if len(sys.argv)>3 else None; N=int(sys.argv[4]) if len(sys.argv)>4 else 20
ours={}
for l in open(tr,encoding='utf8',errors='replace'):
    f=l.rstrip('\n').split('\t')
    if len(f)<6: continue
    ours.setdefault(f[0],{})[int(f[1])]=(int(f[2]),f[3],int(f[4]),f[5])
def cls(p):
    # langserve:/jar/JAR/java/util/Map.java
    if not p.startswith('langserve:/jar/'): return None
    return p[15:].split('/',1)[1].rsplit('.java',1)[0].replace('/','.')
def unarr(t):
    while True:
        m=re.search(r'array\[((?:[^\[\]]|\[(?:[^\[\]]|\[(?:[^\[\]]|\[[^\]]*\])*\])*\])*)\]',t)
        if not m: return t
        t=t[:m.start()]+m.group(1)+'<>'+t[m.end():]
def simp(t):
    t=re.sub(r'@[\w.]+(\([^()]*\))?\s*','',t).replace(' []','[]')
    t=re.sub(r'\b(?:[a-z_][\w]*\.)+','',t)
    return unarr(t).replace('[]','{}').replace('[','<').replace(']','>').replace('<>','{}')
def full(t):
    t=re.sub(r'capture#\d+ of ','',re.sub(r'@[\w.]+(\([^()]*\))?\s*','',t))
    t=re.sub(r'\b(?:\w+\.)+(?=\w)','',simp(t)); return re.sub(r'\? extends Object\b','?',t).replace(' ','')
def er(t):
    t=simp(t); d=0; o=''
    for c in t:
        if c=='<': d+=1
        elif c=='>': d-=1
        elif d==0: o+=c
    return o.split('.')[-1].strip()
cnt=collections.Counter(); why=collections.Counter(); ex=collections.defaultdict(list); tcnt=collections.Counter(); fcnt=collections.Counter()
src={}
def text(p):
    if p not in src: src[p]=open(p,'rb').read()
    return src[p]
def line(p,at):
    b=text(p); return b.count(b'\n',0,at)+1
def ctx(p,at):
    b=text(p); s=b.rfind(b'\n',0,at)+1; e=b.find(b'\n',at); return b[s:e].decode('utf8','replace').strip()[:150]
cur=None
new={}; anon=set()
for l in open(ora,encoding='utf8'):
    f=l.rstrip('\n').split('\t')
    if f[0]=='U': cur=f[1]
    elif f[0]=='N': new[(cur,int(f[1]))]=(f[2],int(f[3])); anon.add((cur,int(f[1]))) if '<anonymous' in f[4] else 0
OBJ={'equals','hashCode','toString','getClass','notify','notifyAll','wait'}
for l in open(ora,encoding='utf8'):
    f=l.rstrip('\n').split('\t')
    if f[0]=='U': cur=f[1]; mine=ours.get(cur); 
    if f[0] not in 'ISR' or mine is None: continue
    at=int(f[1]); kind,path,to,name,ty,ety=f[2],f[3],int(f[4]),f[5],f[6],f[7]
    if name in('this','super','class','length') and kind in('VAR','MTH'):
        if name!='length': continue
    if kind=='?' : continue
    if kind in('PCK','NIL') or path in('package',): continue
    m=mine.get(at)
    if kind=='TYP' and (cur,at) in new and m and ((m[1],m[2])==new[(cur,at)] or (cur,at) in anon and m[1]==path): m=(m[0],path,to,m[3])
    if m and m[0]==4 and kind=='MTH' and name in('values','valueOf','clone'): m=(1,path if path[0]=='/' else m[1],to,m[3])
    if m and name in OBJ and m[1].endswith('/java/lang/Object.java') : m=(1,path if path[0]=='/' else m[1],to,m[3]); path=path if path[0]=='/' else 'class:java.lang.Object'
    if m and name=='clone' and path=='class:Array': m=(1,'',0,''); path='array'
    if m is None: r='none'; m=(0,'<no token>',0,'')
    elif path=='array': r='same' if m[0] in(1,4) or m[3]=='int' else 'none' if m[0]==0 else 'diff'
    elif m[1]=='type parameter' and kind=='TYP' and ty.split(' ')[-1]==name: r='same'
    elif path=='none': r='none' if m[0]==0 else 'same'
    elif path.startswith('class:'):
        c=path[6:]
        if m[1]=='' : r='none'
        else:
            k=cls(m[1]); r='same' if k==c else 'diff'
    else:
        if m[1]=='': r='none'
        elif m[1]==path and m[2]==to: r='same'
        else: r='diff'
    if m[0]==5: r='absent' if r!='same' else r
    cnt[r]+=1; k2=r+' '+kind; why[k2]+=1
    if show and (show==r or show==k2): ex[r].append((cur,at,name,kind,path,to,ty,m))
    if r=='same' and kind=='VAR' and ety!='?':
        t='same' if er(m[3])==er(ety) or er(m[3])==er(ty) or er(m[3])==ty.split(' ')[-1] else 'none' if m[3] in('','?') else 'diff'
        tcnt[t]+=1
        u='same' if full(m[3])==full(ty) else 'none' if m[3] in('','?') else 'diff'
        fcnt[u]+=1
        if show=='full' and u=='diff' and len(ex['type'])<N: ex['type'].append((cur,at,name,kind,path,to,ty,m))
        if show=='type' and t=='diff' or show=='ntype' and t=='none': ex['type'].append((cur,at,name,kind,path,to,ty,m))
t=sum(cnt.values()) or 1
print('uses',t,{k:f'{v} ({100*v/t:.2f}%)' for k,v in cnt.items()}); print(dict(why)); print('variable types, erased',dict(tcnt)); print('variable types, with arguments',dict(fcnt))
import random
for r in ex:
    random.seed(4); s=ex[r]; s=random.sample(s,min(N,len(s)))
    for cur,at,name,kind,path,to,ty,m in s:
        w=path+(':%d'%line(path,to) if path.startswith('/') else ''); v=m[1]+(':%d'%line(m[1],m[2]) if m[1].startswith('/') else '')
        S=lambda x:x
        print(f"{S(cur)}:{line(cur,at)} {name} {kind}\n   {ctx(cur,at)}\n   javac {S(w)} {ty[:110]}\n   ours  def={m[0]} {S(v)} {m[3][:110]}")
