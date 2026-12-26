#!/usr/bin/env python3
"""Checks every case under this directory against the installed Go toolchain, offline.

Error markers are compared with the compiler's error lines, both ways. Type and definition
markers are compared with what go/types (the checker the toolchain is built on) records.
Usage: verify.py [case ...]
"""
import json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

ORACLE = r'''
package main

import (
	"encoding/json"
	"go/ast"
	"go/build"
	"go/importer"
	"go/parser"
	"go/token"
	"go/types"
	"os"
	"path/filepath"
	"sort"
	"strings"
)

type query struct {
	File      string `json:"file"`
	Line, Col int
}
type answer struct {
	Type, Def string
}

var (
	root, mod string
	version   string
	fset      = token.NewFileSet()
	std       types.Importer
	done      = map[string]*types.Package{}
	errs      []string
	info      = &types.Info{
		Types: map[ast.Expr]types.TypeAndValue{}, Defs: map[*ast.Ident]types.Object{},
		Uses: map[*ast.Ident]types.Object{}, Instances: map[*ast.Ident]types.Instance{},
	}
	files = map[string]*ast.File{}
	owner = map[string]*types.Package{}
)

type imp struct{}

func (imp) Import(path string) (*types.Package, error) {
	if path == mod || strings.HasPrefix(path, mod+"/") {
		if p := done[path]; p != nil {
			return p, nil
		}
		dir := filepath.Join(root, strings.TrimPrefix(path, mod))
		return check(path, parse(dir, "lib")), nil
	}
	return std.Import(path)
}

// parse returns the files of one kind: "lib", "test" (same package) or "xtest".
func parse(dir, kind string) []*ast.File {
	entries, _ := os.ReadDir(dir)
	var out []*ast.File
	for _, e := range entries {
		n := e.Name()
		if e.IsDir() || !strings.HasSuffix(n, ".go") {
			continue
		}
		if ok, _ := build.Default.MatchFile(dir, n); !ok {
			continue
		}
		full := filepath.Join(dir, n)
		rel, _ := filepath.Rel(root, full)
		f := files[rel]
		if f == nil {
			var err error
			f, err = parser.ParseFile(fset, full, nil, parser.ParseComments)
			if err != nil {
				errs = append(errs, err.Error())
			}
			if f == nil {
				continue
			}
			files[rel] = f
		}
		test := strings.HasSuffix(n, "_test.go")
		x := test && strings.HasSuffix(f.Name.Name, "_test")
		if (kind == "lib" && !test) || (kind == "test" && !x) || (kind == "xtest" && x) {
			out = append(out, f)
		}
	}
	return out
}

func check(path string, fs []*ast.File) *types.Package {
	conf := types.Config{Importer: imp{}, GoVersion: version,
		Error: func(err error) { errs = append(errs, err.Error()) }}
	p, _ := conf.Check(path, fset, fs, info)
	done[path] = p
	for _, f := range fs {
		rel, _ := filepath.Rel(root, fset.Position(f.Pos()).Filename)
		owner[rel] = p
	}
	return p
}

func main() {
	root = os.Args[1]
	gomod, _ := os.ReadFile(filepath.Join(root, "go.mod"))
	for _, l := range strings.Split(string(gomod), "\n") {
		if f := strings.Fields(l); len(f) == 2 && f[0] == "module" {
			mod = f[1]
		} else if len(f) == 2 && f[0] == "go" {
			version = "go" + f[1]
		}
	}
	build.Default.Dir = root
	std = importer.ForCompiler(fset, "gc", nil)
	var dirs []string
	filepath.WalkDir(root, func(p string, d os.DirEntry, err error) error {
		if d.IsDir() {
			dirs = append(dirs, p)
		}
		return nil
	})
	sort.Strings(dirs)
	for _, dir := range dirs {
		rel, _ := filepath.Rel(root, dir)
		path := mod
		if rel != "." {
			path += "/" + filepath.ToSlash(rel)
		}
		if len(parse(dir, "lib")) > 0 && done[path] == nil {
			check(path, parse(dir, "lib"))
		}
		lib := done[path]
		if t := parse(dir, "test"); len(t) > len(parse(dir, "lib")) {
			check(path, t)
		}
		if x := parse(dir, "xtest"); len(x) > 0 {
			check(path+"_test", x)
		}
		if lib != nil {
			done[path] = lib
		}
	}
	var qs []query
	json.NewDecoder(os.Stdin).Decode(&qs)
	res := []answer{}
	for _, q := range qs {
		var a answer
		f, pkg := files[q.File], owner[q.File]
		if f != nil {
			ast.Inspect(f, func(n ast.Node) bool {
				id, ok := n.(*ast.Ident)
				if !ok {
					return true
				}
				p := fset.Position(id.Pos())
				if p.Line != q.Line || p.Column != q.Col {
					return true
				}
				qual := func(o *types.Package) string {
					if pkg != nil && o.Path() == pkg.Path() {
						return ""
					}
					return o.Name()
				}
				obj := info.Uses[id]
				if obj == nil {
					obj = info.Defs[id]
				}
				if inst, ok := info.Instances[id]; ok {
					a.Type = types.TypeString(inst.Type, qual)
				} else if obj != nil && obj.Type() != nil {
					a.Type = types.TypeString(obj.Type(), qual)
				}
				if obj != nil && obj.Pos().IsValid() {
					d := fset.Position(obj.Pos())
					if r, err := filepath.Rel(root, d.Filename); err == nil && !strings.HasPrefix(r, "..") {
						if r == q.File {
							a.Def = itoa(d.Line)
						} else {
							a.Def = r + ":" + itoa(d.Line)
						}
					}
				}
				return true
			})
		}
		res = append(res, a)
	}
	json.NewEncoder(os.Stdout).Encode(map[string]any{"answers": res, "errors": errs})
}

func itoa(n int) string {
	b, _ := json.Marshal(n)
	return string(b)
}
'''

ENV = dict(os.environ, GOFLAGS="-mod=mod", GOPROXY="off", GOTOOLCHAIN="local", GOWORK="off", GOSUMDB="off")
MARK = re.compile(r"^(\s*//\s*)\^ (type|def): (.*?)\s*$")


def markers(root):
    errors, queries = set(), []
    for dp, _, names in os.walk(root):
        for name in sorted(names):
            if not name.endswith(".go"):
                continue
            rel = os.path.relpath(os.path.join(dp, name), root)
            with open(os.path.join(dp, name), encoding="utf-8") as f:
                lines = f.read().split("\n")
            for i, line in enumerate(lines, 1):
                m = MARK.match(line)
                if m:
                    col = len(m.group(1).encode()) + 1
                    queries.append((rel, i - 1, col, m.group(2), m.group(3)))
                elif re.search(r"// ERROR\b", line):
                    errors.add((rel, i))
    return errors, queries


def compile_errors(tmp):
    """go build, and for projects with test files also go test: the errors of both."""
    cmds = [["go", "build"]]
    if any(n.endswith("_test.go") for _, _, ns in os.walk(tmp) for n in ns):
        cmds.append(["go", "test", "-vet=off", "-run=^$"])
    code, found, out = 0, set(), ""
    for cmd in cmds:
        r = subprocess.run(cmd + ["-p=1", "-gcflags=./...=-e", "./..."], cwd=tmp, env=ENV,
                           capture_output=True, text=True, timeout=600)
        code = code or r.returncode
        text = r.stdout + r.stderr
        out += text
        # The second pattern is the go command's own refusal, which it indents.
        for m in re.finditer(r"^(?:vet: )?(\S+?\.go):(\d+)(?::\d+)?: |"
                             r"^\t(\S+?\.go):(\d+):\d+: use of internal package", text, re.M):
            path, line = m.group(1) or m.group(3), m.group(2) or m.group(4)
            path = os.path.relpath(path, tmp) if os.path.isabs(path) else os.path.normpath(path)
            found.add((path, int(line)))
    return code, found, out


def main():
    cases = sys.argv[1:] or sorted(
        d for d in os.listdir(HERE) if os.path.isdir(os.path.join(HERE, d)) and not d.startswith((".", "_")))
    failed = nerr = ntype = ndef = 0
    with tempfile.TemporaryDirectory() as work:
        odir = os.path.join(work, "oracle")
        os.mkdir(odir)
        with open(os.path.join(odir, "main.go"), "w") as f:
            f.write(ORACLE)
        with open(os.path.join(odir, "go.mod"), "w") as f:
            f.write("module oracle\n\ngo 1.27\n")
        oracle = os.path.join(work, "oracle.bin")
        subprocess.run(["go", "build", "-o", oracle, "."], cwd=odir, env=ENV, check=True)
        for case in cases:
            src = os.path.join(HERE, case)
            tmp = os.path.join(work, "case")
            shutil.rmtree(tmp, ignore_errors=True)
            shutil.copytree(src, tmp)
            expected, queries = markers(tmp)
            code, found, out = compile_errors(tmp)
            problems = []
            for p in sorted(expected - found):
                problems.append("marked but not reported: %s:%d" % p)
            for p in sorted(found - expected):
                problems.append("reported but not marked: %s:%d" % p)
            if (code != 0) != bool(expected):
                problems.append("exit status %d" % code)
            if queries:
                qs = [{"file": q[0], "line": q[1], "col": q[2]} for q in queries]
                r = subprocess.run([oracle, tmp], input=json.dumps(qs), env=ENV, cwd=tmp,
                                   capture_output=True, text=True, timeout=600)
                answers = json.loads(r.stdout)["answers"] if r.returncode == 0 else []
                if len(answers) != len(queries):
                    problems.append("oracle failed: " + r.stderr[-500:])
                for q, a in zip(queries, answers):
                    got = a["Type" if q[3] == "type" else "Def"]
                    if got != q[4]:
                        problems.append("%s:%d col %d %s: marked %r, go/types says %r" % (*q[:4], q[4], got))
            nerr += len(expected)
            ntype += sum(q[3] == "type" for q in queries)
            ndef += sum(q[3] == "def" for q in queries)
            if problems:
                failed += 1
                print("FAIL", case)
                for p in problems:
                    print("    " + p)
                if found != expected or code != 0 and not expected:
                    print("    " + "\n    ".join(out.strip().split("\n")[:30]))
    print("%d cases, %d failed; %d expected errors, %d type markers, %d def markers"
          % (len(cases), failed, nerr, ntype, ndef))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
