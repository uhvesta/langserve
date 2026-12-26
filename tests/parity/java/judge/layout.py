# layout.py WS JAVAC_TESTS: JAVAC_TESTS is test/langtools/tools/javac of an openjdk/jdk checkout.
# Lays javac's own tests out as one workspace, one package per test, with what javac says.
import os,re,sys,json,shutil,collections
R=sys.argv[2]
W=sys.argv[1]
shutil.rmtree(W,ignore_errors=True); os.makedirs(W)
plan={}; n=0; skip=collections.Counter()
for d,ds,fs in sorted(os.walk(R)):
    ds.sort()
    for f in sorted(fs):
        if not f.endswith('.java'): continue
        p=os.path.join(d,f)
        try: s=open(p,encoding='utf-8').read()
        except UnicodeDecodeError: skip['encoding']+=1; continue
        if '@test' not in s: continue
        head=s[:s.index('*/',s.index('@test'))] if '*/' in s[s.index('@test'):] else s
        comp=[l for l in re.findall(r'@(compile\S*)((?:[^@]|@(?!\w))*)',head)]
        if '@compile' not in head and '@run' in head: comp=[('compile','')]
        if not comp: comp=[('compile','')]
        # One invocation decides: the last one with a golden file and no old release, else the first.
        best=None
        for c in comp:
            a=' '.join(re.sub(r'\n\s*\*?',' ',c[1]).split())
            old=re.search(r'(?:-source|--source|--release|-release)[ =](\S+)',a)
            if old and not re.match(r'(2[1-9]|\$\{)',old[1]): continue
            if 'enable-preview' in a or 'module' in a or '-processor' in a or '-Werror' in a or '-implicit' in a or '-A' in a: continue
            best=(c[0],a)
            if 'ref=' in c[0]: break
        if best is None: skip['options']+=1; continue
        m=re.search(r'ref=([^/\s]+)',best[0]); fail='fail' in best[0]
        exp=collections.defaultdict(list)
        if m:
            o=os.path.join(d,m[1])
            if not os.path.exists(o): skip['no golden']+=1; continue
            for l in open(o,encoding='utf-8',errors='replace'):
                x=re.match(r'(\S+\.java):(\d+):(\d+): compiler\.err\.([\w.]+)(.*)',l)
                if x: exp[os.path.basename(x[1])].append((int(x[2]),x[4],x[5].strip()[:140]))
        elif fail: skip['fails without golden']+=1; continue
        files=[f]+[x for x in re.findall(r'[\w./$-]+\.java',best[1]) if x!=f]
        for b in re.findall(r'@build\s+([^@*]*)',head): files+=[x.split('/')[-1].replace('.','/')+'.java' for x in b.split() if re.match(r'[\w.]+$',x)]
        if any('..' in x for x in files) or '@library' in head and '/lib' not in head: pass
        n+=1; t='t%04d'%n; out=os.path.join(W,t); os.makedirs(out)
        for x in dict.fromkeys(files):
            q=os.path.join(d,x)
            if not os.path.isfile(q): continue
            z=open(q,encoding='utf-8',errors='replace').read()
            pk=re.search(r'(?m)^\s*(?:@\w+\s+)*package\s+[\w.]+\s*;',re.sub(r'/\*.*?\*/',lambda k:re.sub(r'[^\n]',' ',k[0]),z,flags=re.S))
            if not pk and os.path.basename(x) not in('module-info.java','package-info.java'): z='package %s; '%t+z
            dst=os.path.join(out,x.replace('../','up/')); os.makedirs(os.path.dirname(dst),exist_ok=True)
            open(dst,'w').write(z)
            plan[t+'/'+x.replace('../','up/')]={'src':os.path.relpath(q,R),'neg':bool(m and exp),'exp':exp.get(os.path.basename(x),[])}
json.dump(plan,open(W+'.json','w'))
print(n,'tests',len(plan),'files',dict(skip))
