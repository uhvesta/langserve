# Extracts the Rust Reference's code blocks and runs `langserve check` over them.
import sys,re,os,glob,subprocess,json,shutil,collections
SRC=os.environ['REFERENCE_SRC']; OUT=os.environ['PARITY']+'/ref'
shutil.rmtree(OUT,ignore_errors=True); meta={}
os.makedirs(OUT)
for md in sorted(glob.glob(SRC+'/**/*.md',recursive=True)):
    base=os.path.relpath(md,SRC)[:-3].replace('/','_').replace('-','_')
    lines=open(md).read().split('\n'); i=0; n=0
    while i<len(lines):
        m=re.match(r'^((?:>\s?)*)(\s*)(`{3,})(.*)$',lines[i])
        if not m: i+=1; continue
        pre,ind,tick,info=m[1],m[2],m[3],m[4].strip(); start=i+1; body=[]; i+=1
        while i<len(lines):
            l=lines[i]
            if pre: l=re.sub(r'^(?:>\s?)+','',l)
            if l.strip()==tick: break
            body.append(l[len(ind):] if l.startswith(ind) else l.lstrip()); i+=1
        i+=1
        tags=[t for t in re.split(r'[, ]+',info) if t]
        if not tags or tags[0] not in('rust','compile_fail'): continue
        if 'ignore' in tags or any(t.startswith('ignore') for t in tags): kind='ignore'
        elif 'compile_fail' in tags: kind='fail'
        else: kind='ok'
        out=[]
        for l in body:
            s=l.lstrip()
            if s.startswith('##'): out.append(l.replace('##','#',1))
            elif s=='#' : out.append('')
            elif s.startswith('# '): out.append(l.replace('# ','',1))
            else: out.append(l)
        src='\n'.join(out)+'\n'
        ed=next((t[7:] for t in tags if t.startswith('edition')),'2021')
        if not re.search(r'\bfn\s+main\s*\(',src) and 'standalone_crate' not in tags:
            head=[l for l in out if re.match(r'\s*#!\[',l)]; rest=[l for l in out if not re.match(r'\s*#!\[',l)]
            src='\n'.join(head)+('\n' if head else '')+'fn main() {\n'+'\n'.join(rest)+'\n}\n'
        d=f'{OUT}/{base}_{n:02d}'; n+=1
        os.makedirs(d+'/src'); open(d+'/src/main.rs','w').write(src)
        open(d+'/Cargo.toml','w').write(f'[package]\nname = "{base}_{n-1:02d}"\nversion = "0.1.0"\nedition = "{ed}"\n')
        code=next((t for t in tags if re.match(r'E\d{4}',t)),'')
        meta[os.path.basename(d)]=(kind,code,f'{os.path.relpath(md,SRC)}:{start}',' '.join(tags))
json.dump(meta,open(OUT+'/meta.json','w'))
print(collections.Counter(k[0] for k in meta.values()))
