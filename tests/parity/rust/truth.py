# What rustc says about every block, to know what there is to catch.
import json,subprocess,re,collections,os
from concurrent.futures import ThreadPoolExecutor
OUT=os.environ['PARITY']+'/ref'; meta=json.load(open(OUT+'/meta.json'))
def run(k):
    ed=re.search(r'edition = "(\d+)"',open(f'{OUT}/{k}/Cargo.toml').read())[1]
    r=subprocess.run(['rustc','--edition',ed,'--crate-type','bin','--emit=metadata','--error-format=json','-o','/dev/null',f'{OUT}/{k}/src/main.rs'],capture_output=True,text=True,env=dict(os.environ,RUSTC_BOOTSTRAP='1'),timeout=60)
    e=[]
    for l in r.stderr.split('\n'):
        try: j=json.loads(l)
        except: continue
        if j.get('level')=='error' and j.get('spans'):
            s=[x for x in j['spans'] if x['is_primary']] or j['spans']
            e.append(((j.get('code') or {}).get('code') or '-',s[0]['line_start'],j['message'][:110]))
    return k,e
with ThreadPoolExecutor(2) as ex: t=dict(ex.map(run,[k for k in meta if meta[k][0]!='ignore']))
json.dump(t,open(OUT+'/../truth.json','w'))
print('ok blocks rustc rejects:',[(k,t[k][0]) for k in t if meta[k][0]=='ok' and t[k]][:20])
c=collections.Counter(x for k in t if meta[k][0]=='fail' for x in {e[0] for e in t[k]}); print(c)
for k in t:
    if meta[k][0]=='fail': print(k,t[k][:2])
