"""uiprep.py: lays out rustc's tests/ui as one package per file, with the expected errors in ui.json."""
import os,re,json
S=os.environ['PARITY']; U=os.environ['RUST_SRC']+'/tests/ui'
out=f'{S}/ui'; os.makedirs(out,exist_ok=True); meta={}; skip={}
def sk(w): skip[w]=skip.get(w,0)+1
for d,_,fs in os.walk(U):
    if '/auxiliary' in d: continue
    for f in fs:
        if not f.endswith('.rs'): continue
        p=os.path.join(d,f); s=open(p,encoding='utf8',errors='replace').read()
        ds=re.findall(r'^\s*//@ ?(?:\[[^\]]*\] ?)?([\w-]+)(?::? *(.*))?$',s,re.M); k={a for a,_ in ds}; dd=dict(ds)
        if k&{'aux-build','aux-crate','aux-bin','proc-macro','aux-codegen-backend'}: sk('aux'); continue
        if 'revisions' in k: sk('revisions'); continue
        if any(a.startswith(('only-','ignore-x86','ignore-linux','ignore-test','ignore-auxiliary')) and a not in('only-64bit','only-x86_64','only-linux','only-unix') for a in k): sk('target'); continue
        if '--target' in dd.get('compile-flags','') or '--cfg' in dd.get('compile-flags',''): sk('flags'); continue
        if re.search(r'^\s*(pub )?mod \w+;',s,re.M) or '#[path' in s or re.search(r'\binclude!',s) or 'no_core' in s: sk('files'); continue
        name=re.sub(r'\W','_',p[len(U)+1:-3])
        errs=[]; kind='pass' if k&{'check-pass','build-pass','run-pass'} else 'fail'
        if kind=='pass': pass
        else:
            e=p[:-3]+'.stderr'
            if os.path.exists(e):
                t=open(e,encoding='utf8',errors='replace').read()
                for m in re.finditer(r'^error(?:\[(E\d+)\])?: (.*)\n(?:[^\n]*\n)*? *--> ([^\n:]+):(\d+):(\d+)',t,re.M):
                    if '\n\n' in m.group(0): continue
                    if m.group(3)=='$DIR/'+f: errs.append((int(m.group(4)),m.group(1) or '-',m.group(2)[:100]))
            else:
                L=s.split('\n')
                for i,l in enumerate(L):
                    for m in re.finditer(r'//~([\^v]*|\|)\s*(ERROR)\b *(.*)',l):
                        a=m.group(1)
                        if a=='|': ln=last
                        else: ln=i+1-a.count('^')+a.count('v')
                        last=ln
                        c=re.search(r'\[(E\d+)\]|(E\d{4})',m.group(3)); errs.append((ln,(c.group(1) or c.group(2)) if c else '-',m.group(3)[:100]))
            if not errs: sk('noerr'); continue
        o=f'{out}/{name}'; os.makedirs(o,exist_ok=True)
        ed=dd.get('edition','2015').strip() ; ed=ed if ed in('2015','2018','2021','2024') else ('2021' if '..' in ed else '2015')
        open(o+'/main.rs','w').write(s); open(o+'/Cargo.toml','w').write(f'[package]\nname = "ui"\nversion = "0.1.0"\nedition = "{ed}"\n[[bin]]\nname = "ui"\npath = "main.rs"\n')
        meta[name]={'src':p[len(U)+1:],'kind':kind,'errs':errs,'features':re.findall(r'#!\[feature\(([^)]*)',s),'n':s.count('\n')}
json.dump(meta,open(f'{S}/ui.json','w')); print(len(meta),{k:sum(1 for m in meta.values() if m['kind']==k) for k in('pass','fail')},skip)
import collections
c=collections.Counter(e[1] for m in meta.values() for e in m['errs']); print(sum(c.values()),c.most_common(60))
