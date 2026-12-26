import json,subprocess,re,collections,sys,os
OUT=os.environ['PARITY']+'/ref'; meta=json.load(open(OUT+'/meta.json'))
env=dict(os.environ,LANGSERVE_NO_CACHE='1')
r=subprocess.run([os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')+'/build/langserve','--root',OUT,'check'],capture_output=True,text=True,env=env).stdout
hits=collections.defaultdict(list)
for l in r.split('\n'):
    m=re.search(r'(\w+)/src/main\.rs:(\d+):(\d+):?\s*(.*)',l)
    if m and m[1] in meta: hits[m[1]].append((int(m[2]),m[4]))
if '-r' in sys.argv: print(r[:3000])
for kind in('ok','ignore'):
    bad=[k for k in meta if meta[k][0]==kind and hits[k]]
    print(f"{kind}: {len(bad)} of {sum(1 for v in meta.values() if v[0]==kind)} blocks with reports")
    for k in bad[:60 if kind=='ok' else 10]: print('  FP',meta[k][2],k,hits[k][:3])
f=[k for k in meta if meta[k][0]=='fail']
print(f"fail: {sum(1 for k in f if hits[k])} of {len(f)} caught")
for k in f:
    if '-v' in sys.argv or hits[k]: print('  ','HIT ' if hits[k] else 'miss',meta[k][1],meta[k][2],k,[h[1] for h in hits[k][:2]])
