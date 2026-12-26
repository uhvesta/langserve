"""The Markdown parser against the examples of a specification.

    python3 tests/markdown_spec.py build/langserve spec.txt [-v]

`spec.txt` is that of commonmark/commonmark-spec, or test/spec.txt or test/extensions.txt of
github/cmark-gfm. Each example's expected HTML says which headings, links, images, code blocks,
code spans, tables and footnotes there are, and to where; the parser must find the same ones.
"""
import collections, html.parser, json, re, subprocess, sys, tempfile, urllib.parse

tool, spec = sys.argv[1:3]
loud = "-v" in sys.argv


def bare(t): return re.sub(r"[\s>\[\]]+", "", t).replace("\\|", "|")
def url(t): return urllib.parse.unquote(t).replace("&amp;", "&")


class Seen(html.parser.HTMLParser):
    """What the HTML of an example holds."""
    def __init__(self, text):
        super().__init__()
        self.out, self.stack = [], []
        self.feed(text)
        self.close()
        self.out += [(k, bare("".join(t))) for k, t in self.stack if k != "h"]

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if re.fullmatch("h[1-6]", tag): self.stack.append((tag, []))
        elif tag == "a" and "data-footnote-ref" in a: self.out.append(("note", ""))
        elif tag == "a" and "footnote-backref" in (a.get("class") or ""): pass
        elif tag == "a" and a.get("href") is not None: self.out.append(("a", url(a["href"])))
        elif tag == "img" and a.get("src") is not None: self.out.append(("img", url(a["src"])))
        elif tag == "pre": self.stack.append(("pre", []))
        elif tag == "table": self.out.append(("table", ""))
        elif tag == "code" and not any(k == "pre" for k, _ in self.stack): self.stack.append(("code", []))

    def handle_startendtag(self, tag, attrs): self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                k, t = self.stack.pop(i)
                self.out.append((k, bare("".join(t))))
                return

    def handle_data(self, d):
        for _, t in self.stack: t.append(d)


def ours(row):
    f = row.split("\t")
    kind, texts = f[0], [json.loads(x) for x in f[1:]]
    if kind == "pre": return ("pre", bare(texts[1]))
    if kind == "code" or re.fullmatch("h[1-6]", kind): return (kind, bare(texts[0]))
    if kind in ("note", "table"): return (kind, "")
    if kind == "bare" and texts[0].startswith("www."): return ("a", url("http://" + texts[0]))
    if kind in ("a", "bare", "a@") and re.fullmatch(r"[^:/]+@[^/]+", texts[0]): return ("a", "mailto:" + url(texts[0]))
    return (kind.rstrip("@").replace("bare", "a"), url(texts[0]))


text = open(spec, encoding="utf-8").read()
cases = []
for m in re.finditer(r"(?ms)^`{32} example([^\n]*)\n(.*?)^\.\n(.*?)^`{32}$", text):
    cases.append((text[: m.start()].count("\n") + 1, m[1].strip(), m[2].replace("→", "\t"), m[3].replace("→", "\t")))
with tempfile.NamedTemporaryFile("w", suffix=".txt") as f:
    f.write("\1".join(c[2] for c in cases))
    f.flush()
    raw = subprocess.run([tool, "dump", f.name], capture_output=True, text=True, timeout=60)
    if raw.returncode: sys.exit("the parser failed: " + raw.stderr[-500:])
good, wrong = 0, []
plain = "title: CommonMark Spec" in text[:200]
for (line, tag, md, want), got in zip(cases, raw.stdout.split("\1"), strict=False):
    # Tags written out in the Markdown are the reader's, not the parser's.
    a = collections.Counter(x for x in Seen(want).out if not (x[0] in ("table", "pre", "code") and re.search("<" + x[0] + r"\b", md)))
    rows = [r for r in got.split("\n") if r]
    if plain: rows = [r for r in rows if not r.startswith(("bare", "table", "note"))]
    # Plain addresses are links where the example says so.
    if "GitHub Flavored Markdown Spec" in text[:200] and "autolink" not in tag: rows = [r for r in rows if not r.startswith("bare")]
    b = collections.Counter(ours(r) for r in rows)
    if a == b: good += 1
    else: wrong.append((line, tag, md, a - b, b - a))
print("%s: %d of %d examples" % (spec, good, len(cases)))
if loud:
    for line, tag, md, a, b in wrong: print("line %d %s\n%s\n  missing %s\n  extra   %s" % (line, tag, md, dict(a), dict(b)))
sys.exit(bool(wrong))
