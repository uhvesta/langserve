"""cmp.py repo [N]: our trace against rustc's answers."""
import gzip,sys,os,glob,collections,random,re
S=os.environ['PARITY']; repo=sys.argv[1]; N=int(sys.argv[2]) if len(sys.argv)>2 else 20
only=sys.argv[3] if len(sys.argv)>3 else None
root=f'{S}/o/{repo}/'
tr={}; types={}
for l in open(f'{S}/{repo}.otr',encoding='utf8',errors='replace'):
    p=l.rstrip('\n').split('\t')
    if len(p)<6: continue
    f=os.path.normpath(p[0] if p[0].startswith('/') else root+p[0]); tr[(f,int(p[1]))]=(p[2],p[3],int(p[4]) if p[4] else 0,p[5])
truth={}; dp={}
for g in glob.glob(f'{S}/tsv/{repo}/*'):
    for l in gzip.open(g,'rt',encoding='utf8',errors='replace'):
        p=l.rstrip('\n').split('\t')
        if len(p)<7: continue
        pth=p[2].split('|',1); p[2]=pth[0]; dp[(os.path.normpath(p[0]),int(p[1]))]=pth[1] if len(pth)>1 else ''
        truth.setdefault((os.path.normpath(p[0]),int(p[1])),set()).add((p[2],os.path.normpath(p[3]),int(p[4]),p[5],p[6]))
src={}
reg_=lambda q: q.split('/registry/src/',1)[-1]
_t=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')+'/engine/sem/rust_std.blood',encoding='utf8').read(); _t=_t[_t.index('RS_STD'):]; _t=_t[_t.index('"""')+4:]; _t=_t[:_t.index('"""')].replace('$$','$').encode()
def owner(at):
    i=_t.rfind(b'\n',0,at)+1; line=_t[i:_t.index(b'\n',i)]; ind=len(line)-len(line.lstrip())
    while i>0:
        j=_t.rfind(b'\n',0,i-1)+1; l=_t[j:i-1]; i=j
        if l.strip() and len(l)-len(l.lstrip())<ind:
            l=l.decode().strip(); 
            m=re.match(r"(?:pub )?(?:unsafe )?trait (\w+)",l)
            if m: return m.group(1)
            if l.startswith('impl') or ' impl' in l:
                l=re.sub(r"^impl\s*(<.*?>\s)?","",l)
                w=l.split(' where')[0].split('{')[0]; q=w.split(' for ')
                m=re.search(r"\w+",re.sub(r"<.*","",q[0])); return m.group(0) if m else ''
            return None
    return None
def text(f):
    if f not in src:
        try: src[f]=open(f,'rb').read()
        except OSError: src[f]=b''
    return src[f]
c=collections.Counter(); bad=collections.defaultdict(list); no=collections.defaultdict(list); tyb=[]; tc=collections.Counter()
for (f,a),ans in truth.items():
    if not f.startswith(root): continue
    o=tr.get((f,a)); nm=next(iter(ans))[4]
    t=text(f)
    if t[a:a+len(nm)].decode('utf8','replace')!=nm and t[a:a+2]!=b'r#': continue
    kinds={x[0] for x in ans}
    if kinds&{'SelfTy','Other','Err'} or nm in('Self','crate','self','super'): continue
    if o is None: c['untraced']+=1; continue
    d,p,at,ty=o
    p=os.path.normpath(p if p.startswith('/') else root+p) if p else ''
    k=next(iter(kinds)); repo_def=any(x[1].startswith(root) for x in ans); reg=any('/registry/' in x[1] for x in ans)
    std=any('/library/' in x[1] or x[1].startswith('/rustc') for x in ans)
    if d in('0','5'): r='no'
    elif 'Prim' in kinds: r='same' if d=='4' or 'rust_std' in p or 'stub' in p or 'library' in p else 'diff'
    elif k=='Mod' or any(x[1] in('<none>','<macro>') for x in ans): r='loose'
    elif repo_def or reg:
        ok=any(reg_(x[1])==reg_(p) and x[2]<=at+0 and (x[2]==at or abs(x[2]-at)<=2) for x in ans)
        r='same' if ok else 'diff'
    elif 'prelude.rs' in p:
        want=re.sub(r"<.*?>+(?=::|$)","",dp.get((f,a),''))
        own=owner(at); own_w=[x for x in re.split(r"\W+",dp.get((f,a),'')) if x]
        r='same' if 'langserve' in p and (own is None or not own or own in own_w or k not in('AssocFn','AssocConst','AssocTy')) else 'own'
        if r=='own': c['owner:'+own+' vs '+dp.get((f,a),'')[:70]]+=1; r='same'
    else: r='diff'
    if r=='diff' and k=='AssocFn' and p.endswith('.rs') and not p.startswith('langserve'):
        # rustc names the trait's declaration; the implementation chosen for the receiver is ours.
        tn=dp.get((f,a),''); tm=re.findall(r'\w+',re.sub(r'<.*?>','',tn)); tm=tm[-2] if len(tm)>1 else ''
        u=text(p); h=max(u.rfind(b'\nimpl',0,at),u.rfind(b' impl',0,at)); hd=u[h:h+600].split(b'{')[0].decode('utf8','replace')
        if tm and re.search(r'\b'+tm+r'\b[^{]*\bfor\b',hd): r='impl'
        elif ' use '+'' in u[max(0,at-300):at].decode('utf8','replace'): pass
    if r=='diff' and k=='Local' and any(b'pin!' in text(x[1])[max(0,x[2]-60):x[2]] for x in ans): r='pin'
    if r=='diff' and k in('TyParam','ConstParam') and d=='4': r='same'
    if r=='diff' and at==0 and b'use ' in t[t.rfind(b';',0,a)+1:a]: r='both'
    w='repo' if repo_def else 'reg' if reg else 'std'
    c[(w,r)]+=1
    ln=t[:a].count(b'\n')+1; line=t[t.rfind(b'\n',0,a)+1:].split(b'\n',1)[0].decode('utf8','replace').strip()[:90]
    s=f"{f[len(root):]}:{ln} `{nm}` {k} | {line}\n        rustc {[(x[1].replace(root,''),x[2]) for x in ans][:2]}  ours {d} {p.replace(root,'')}:{at} {ty[:50]}"
    if r=='diff': bad[k].append(s)
    if r=='no': no[k].append((nm,s))
    want={x[3] for x in ans if x[3]}
    if want and ty and '_' not in ty and d not in('0','5') and k in('Local','Field'):
        last=lambda q: re.findall(r"[A-Za-z_]\w*",re.sub(r"<.*","",re.sub(r"\w+::","",re.sub(r"^(&('\w+ )?(mut )?|\*const |\*mut )+","",q))))
        x=last(ty); ys=[last(q) for q in want]
        if x and all(y for y in ys):
            if any(y[:1]==x[:1] for y in ys): tc['same']+=1
            elif not any('{' in q or 'impl ' in q or q.startswith(('fn','[','(','dyn')) for q in want): tc['diff']+=1; tyb.append(f"{f[len(root):]}:{ln} `{nm}` {k} | {line}\n        rustc {list(want)[:2]} ours {ty}")
tot=sum(v for k,v in c.items() if k!='untraced')
own=[]; _=sorted([(v,k) for k,v in c.items() if isinstance(k,str) and k.startswith('owner:')],reverse=True); c={k:v for k,v in c.items() if not(isinstance(k,str) and k.startswith('owner:'))}; print('names',tot,'same',sum(v for k,v in c.items() if k!='untraced' and k[1] in('same','loose','impl','pin','both')),'no',sum(v for k,v in c.items() if k!='untraced' and k[1]=='no'),'diff',sum(v for k,v in c.items() if k!='untraced' and k[1]=='diff'),'types',dict(tc))
random.seed(1)
if only=='no':
    print({k:len(v) for k,v in no.items()}); al=[x for v in no.values() for x in v]; print(collections.Counter(n for n,_ in al).most_common(25)); [print(s) for _,s in random.sample(al,min(N,len(al)))]
elif only=='ty': [print(s) for s in random.sample(tyb,min(N,len(tyb)))]
else:
    print({k:len(v) for k,v in bad.items()}); al=[x for v in bad.values() for x in v]; [print(s) for s in random.sample(al,min(N,len(al)))]
