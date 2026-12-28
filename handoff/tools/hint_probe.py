import sys,json,subprocess,os,time
root=os.path.abspath(sys.argv[1]); opts=json.loads(os.environ.get("OPTS",'{"types":true,"parameters":true,"closures":true,"chains":true}'))
p=subprocess.Popen([os.environ.get("BIN","/home/user/wt/hints/build/dev"),"serve"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,cwd=root)
def send(m):
    b=json.dumps(m).encode(); p.stdin.write(b"Content-Length: %d\r\n\r\n"%len(b)+b); p.stdin.flush()
def recv():
    n=0
    while True:
        l=p.stdout.readline()
        if l in (b"\r\n",b""): break
        if l.lower().startswith(b"content-length"): n=int(l.split(b":")[1])
    return json.loads(p.stdout.read(n))
def req(i,method,params):
    send({"jsonrpc":"2.0","id":i,"method":method,"params":params})
    while True:
        m=recv()
        if m.get("id")==i and "method" not in m: return m
req(1,"initialize",{"rootUri":"file://"+root,"capabilities":{"general":{"positionEncodings":["utf-8"]}},"initializationOptions":{"hints":opts}})
send({"jsonrpc":"2.0","method":"initialized","params":{}})
files=sys.argv[2:]
for n,f in enumerate(files):
    text=open(os.path.join(root,f),encoding="utf-8").read()
    send({"jsonrpc":"2.0","method":"textDocument/didOpen","params":{"textDocument":{"uri":"file://%s/%s"%(root,f),"version":1,"text":text,"languageId":"x"}}})
    t=time.time()
    r=req(10+n,"textDocument/inlayHint",{"textDocument":{"uri":"file://%s/%s"%(root,f)},"range":{"start":{"line":0,"character":0},"end":{"line":100000,"character":0}}})
    lines=text.split("\n")
    by={}
    for h in r.get("result") or []:
        by.setdefault(h["position"]["line"],[]).append((h["position"]["character"],h["label"],h.get("kind")))
    print("=== %s  (%.2fs, %d hints)"%(f,time.time()-t,len(r.get("result") or [])))
    for ln,s in enumerate(lines):
        b=s.encode()
        for c,lab,k in sorted(by.get(ln,[]),reverse=True):
            b=b[:c]+("«%s»"%lab).encode()+b[c:]
        if ln in by or os.environ.get("ALL"): print("%3d %s"%(ln+1,b.decode()))
send({"jsonrpc":"2.0","method":"exit"}); p.kill()
