import gzip,json,glob,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
top=os.path.expanduser('~/oss-parity'); R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','tests','')
want={}
for p in glob.glob(R+'parity/snapshots/names-*.json.gz'):
    s=json.load(gzip.open(p)); want[s.get('dir') or os.path.basename(s['url']).removesuffix('.git')]=(s['url'],s['commit'])
for k,v in json.load(open(R+'oss/known.json')).items(): want.setdefault(k,(v['url'],v['commit']))
def go(it):
    n,(u,c)=it; d=os.path.join(top,n)
    if os.path.exists(d+'/.git/shallow'): return n,'have'
    os.makedirs(d,exist_ok=True)
    for a in (['init','-q'],['fetch','-q','--depth','1',u,c],['checkout','-q','FETCH_HEAD']):
        r=subprocess.run(['git','-C',d,*a],capture_output=True,text=True)
        if r.returncode: return n,r.stderr[-200:]
    return n,'ok'
with ThreadPoolExecutor(4) as e:
    for r in e.map(go,sorted(want.items())): print(*r,flush=True)
