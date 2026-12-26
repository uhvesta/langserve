"""What a running server answers must equal what a new one would.

    python3 tests/same_answers.py build/langserve PROJECT [ROUNDS [SEED [EXTENSION]]]

Works on a copy of PROJECT. Each round edits a random file in the editor's memory, then asks one
server that saw all the edits, and for each question a new one that only sees their outcome, about
random names: hover, definition, and completion after a dot. Says where the answers differ. The
parts of a union may come in another order, which follows from what was looked at first."""
import json, os, random, re, shutil, subprocess, sys, tempfile

tool, src = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 40
rnd = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
ext = sys.argv[5] if len(sys.argv) > 5 else ".py"
work = tempfile.mkdtemp(prefix="langserve-answers-")
root = os.path.join(os.path.realpath(work), "p")
shutil.copytree(src, root, symlinks=True, ignore=shutil.ignore_patterns(".git"))
open(os.path.join(root, "langserve.toml"), "w").write("background_check = false\n")
files = sorted(os.path.join(b, f) for b, _, fs in os.walk(root) for f in fs if f.endswith(ext))
WORD = re.compile(r"[A-Za-z_]\w+")


class Server:
    def __init__(s):
        env = {**os.environ, "LANGSERVE_CACHE": os.path.join(work, "cache")}
        s.p = subprocess.Popen([tool, "serve", "--root", root], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=open(os.path.join(work, "log"), "a"), env=env)
        s.n = 0
        s.ask("initialize", {"processId": None, "rootUri": "file://" + root, "capabilities": {}})
        s.note("initialized", {})

    def note(s, method, params, **more):
        b = json.dumps({"jsonrpc": "2.0", "method": method, "params": params, **more}).encode()
        s.p.stdin.write(b"Content-Length: %d\r\n\r\n" % len(b) + b)
        s.p.stdin.flush()

    def ask(s, method, params):
        s.n += 1
        s.note(method, params, id=s.n)
        while True:
            size = 0
            while (h := s.p.stdout.readline()) != b"\r\n":
                if not h:
                    save()
                    sys.exit("the server stopped at %s %s; its words are in %s/log" % (method, params, work))
                if h.lower().startswith(b"content-length:"): size = int(h.split(b":")[1])
            m = json.loads(s.p.stdout.read(size))
            if m.get("id") == s.n and "method" not in m: return m.get("result")

    def open(s, path, text):
        s.note("textDocument/didOpen", {"textDocument": {"uri": "file://" + path, "languageId": "python", "version": 1, "text": text}})

    def close(s):
        s.p.kill()
        s.p.wait()


def edited(text):
    lines = text.split("\n")
    i = rnd.randrange(len(lines))
    kind = rnd.randrange(7)
    words = WORD.findall(text)
    if kind == 0: del lines[i]
    elif kind == 1: lines.insert(i, lines[i])
    elif kind == 2: lines[i] = lines[i][:rnd.randrange(len(lines[i]) + 1)]
    elif kind == 3: lines.insert(i, re.match(r"\s*", lines[i])[0] + "%s = %s" % (rnd.choice(words), rnd.choice(words)))
    else:
        # One name for another: in a body, a signature, an import or a base class.
        want = {4: r"\s*(from|import) ", 5: r"\s*(async def|def|class) ", 6: r""}[kind]
        at = [k for k, l in enumerate(lines) if re.match(want, l) and WORD.search(l)]
        if at:
            i = rnd.choice(at)
            m = rnd.choice(list(WORD.finditer(lines[i])))
            lines[i] = lines[i][:m.start()] + rnd.choice(words) + lines[i][m.end():]
    return "\n".join(lines)


def ordered(r):
    if isinstance(r, dict) and "items" in r: r = r["items"]
    return sorted((json.dumps(x, sort_keys=True) for x in r)) if isinstance(r, list) else r


def save():
    for p, t in texts.items(): open(p, "w", encoding="utf-8").write(t)


def same(a, b):
    parts = lambda x: sorted(re.findall(r"\w+|\S", json.dumps(x)))
    return a == b or parts(a) == parts(b)


def cut(a, b):
    if isinstance(a, list) and isinstance(b, list): a, b = [x for x in a if x not in b], [x for x in b if x not in a]
    return str(a)[:700], str(b)[:700]


texts, asked, bad = {}, 0, 0
old = Server()
for k in range(rounds):
    # Mostly a file that is open, so that edits meet what was kept.
    path = rnd.choice(sorted(texts)) if texts and rnd.random() < 0.6 else rnd.choice(files)
    if path not in texts:
        texts[path] = open(path, encoding="utf-8", errors="replace").read()
        old.open(path, texts[path])
    if len(texts[path]) < 20: continue
    if rnd.random() < 0.7:
        texts[path] = edited(texts[path])
        old.note("textDocument/didChange", {"textDocument": {"uri": "file://" + path, "version": k + 2}, "contentChanges": [{"text": texts[path]}]})
    for _ in range(4):
        path = path if rnd.random() < 0.7 else rnd.choice(sorted(texts))
        text = texts[path]
        dots = [m.start() + 1 for m in re.finditer(r"(?<=\w)\.(?=[A-Za-z_])", text)]
        kind = rnd.choice(["hover", "hover", "definition", "completion"])
        spots = dots if kind == "completion" else [m.start() for m in WORD.finditer(text)]
        if not spots: continue
        at = rnd.choice(spots)
        line, col = text.count("\n", 0, at), len(text[text.rfind("\n", 0, at) + 1:at].encode("utf-16-le")) // 2
        q = ("textDocument/" + kind, {"textDocument": {"uri": "file://" + path}, "position": {"line": line, "character": col}})
        a = ordered(old.ask(*q))
        new = Server()
        for p, t in texts.items(): new.open(p, t)
        b = ordered(new.ask(*q))
        new.close()
        asked += 1
        if not same(a, b):
            bad += 1
            save()
            print("round %d: %s at %s:%d:%d\n  kept %s\n  new  %s" % (k, kind, path, line + 1, col + 1, *cut(a, b)), flush=True)
            if bad == 5: sys.exit("copy in " + root)
old.close()
print("%d questions, %d answered otherwise" % (asked, bad))
if bad: sys.exit("copy in " + root)
shutil.rmtree(work)
