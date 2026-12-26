"""Writes engine/pyt/shed_data.blood from a typeshed checkout.

    python3 -I tools/pack_typeshed.py TYPESHED

Comments and blank lines go, one space indents a level, and each file is deflated on its own so that
only what a project imports is ever unpacked."""
import base64, io, os, sys, tokenize, zlib

top = os.path.join(sys.argv[1], "stdlib")


def squeeze(text):
    lines = text.split("\n")
    for t in tokenize.generate_tokens(io.StringIO(text).readline):
        if t.type == tokenize.COMMENT: lines[t.start[0] - 1] = lines[t.start[0] - 1][:t.start[1]]
    out = []
    for l in lines:
        l = l.rstrip()
        body = l.lstrip()
        if l: out.append(" " * ((len(l) - len(body)) // 4) + body if (len(l) - len(body)) % 4 == 0 else l)
    return "\n".join(out) + "\n"


files, since = {}, {}
for line in open(os.path.join(top, "VERSIONS")):
    line = line.split("#")[0].strip()
    if line:
        name, span = line.split(":")
        since[name.strip()] = span.strip()
for d, _, names in os.walk(top):
    for n in names:
        if n.endswith(".pyi"):
            p = os.path.join(d, n)
            files[os.path.relpath(p, top)[:-4]] = squeeze(open(p, encoding="utf-8").read())

index, data, at = [], [], 0
for path in sorted(files):
    raw = files[path].encode()
    packer = zlib.compressobj(9, zlib.DEFLATED, -15)
    b = base64.b64encode(packer.compress(raw) + packer.flush()).decode().rstrip("=")
    index.append("%s %d %d %d" % (path, at, len(b), len(raw)))
    data.append(b)
    at += len(b)
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engine", "pyt", "shed_data.blood")
with open(out, "w") as f:
    f.write("/// The standard library's stubs of typeshed (github.com/python/typeshed; Apache License 2.0, parts MIT),\n")
    f.write("/// written by tools/pack_typeshed.py. Do not edit.\nnamespace langserve\n\n")
    f.write("/// `path start length size` of each stub in `SHED_DATA`, sorted by path; deflated, then base64.\n")
    f.write('pub const SHED_INDEX: str = "%s"\n\n' % ";".join(index))
    f.write('pub const SHED_DATA: str = "%s"\n' % "".join(data))
print(len(files), "stubs,", at, "bytes")
