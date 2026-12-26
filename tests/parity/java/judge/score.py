# How to run, from tests/parity/java/judge (truth.tsv.gz keeps javac 21's answers, so Judge is only
# needed again when the tests change):
#   python3 -I layout.py WS JAVAC_TESTS; gzip -dc truth.tsv.gz > TRUTH
#   langserve check --root WS > OUT; python3 -I score.py WS TRUTH OUT [false|KEY]
#   anew: javac -d cls Judge.java && java -cp cls Judge WS TMPDIR > TRUTH
# score.py WS TRUTH OUT [false|KEY]: javac 21 itself is the judge.
import sys,re,collections,os
W,T,O=sys.argv[1:4]; must=collections.defaultdict(list); may=collections.defaultdict(list); crash=set(); mod=set()
for l in open(T,errors='replace'):
    p=l.rstrip('\n').split('\t')
    if len(p)<5: continue
    f,a,b,k,m=p[0],int(p[1]),int(p[2]),p[3],p[4]
    if k=='crash': crash.add(f.split('/')[0]); continue
    # Compiler internals a plain javac does not export: the test needs flags we do not model.
    if k.startswith('not.def.access') or k=='package.not.visible': mod.add(f.split('/')[0])
    (must if m=='must' else may)[f].append((a,b,k,p[5] if len(p)>5 else ''))
got=collections.defaultdict(list); n=0
for l in open(O,errors='replace'):
    m=re.match(r'(\S+?\.java):(\d+):(\d+): error: (.*)',l)
    if m: got[m[1]].append((int(m[2]),m[4]))
skip=crash|mod
false=[]; tot=collections.Counter(); hit=collections.Counter(); miss=collections.defaultdict(list)
for f,v in got.items():
    if f.split('/')[0] in skip: continue
    ok=[(a,b) for a,b,_,_ in must[f]+may[f]]
    for l,m in v:
        if not any(a<=l<=max(a,b) for a,b in ok): false.append((f,l,m))
for f,v in must.items():
    if f.split('/')[0] in skip: continue
    g={l for l,_ in got.get(f,[])}; seen=set()
    for a,b,k,m in v:
        if (a,k) in seen: continue
        seen.add((a,k)); tot[k]+=1
        if any(a<=x<=max(a,b) for x in g): hit[k]+=1
        else: miss[k].append((f,a,m))
print('false',len(false),'in',len({x[0] for x in false}),'files; expected',sum(tot.values()),'caught',sum(hit.values()),'%.1f%%'%(100*sum(hit.values())/max(1,sum(tot.values()))),'; tests left out',len(skip))
line=lambda f,l: (open(W+'/'+f,errors='replace').read().split('\n')+['']*l)[l-1].strip()[:100]
if len(sys.argv)>4:
    k=sys.argv[4]; n=int(sys.argv[5]) if len(sys.argv)>5 else 60
    for f,l,m in (false if k=='false' else miss[k])[:n]: print(f'{f}:{l} {m[:110]} | {line(f,l)}')
else:
    for k,c in tot.most_common(90): print('%4d/%4d %s'%(hit[k],c,k))
