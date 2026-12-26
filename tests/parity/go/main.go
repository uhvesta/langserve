// Every error of the Go type checker in a module, tests included, as JSON lines.
//
//	go run . DIR PATTERN...          errors
//	go run . -names DIR PATTERN...   every name with its definition and type
//
// Unlike `go build` it goes on after an error, also into the packages that import a broken one.
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"go/ast"
	"go/types"
	"os"

	"golang.org/x/tools/go/packages"
)

func names(out *json.Encoder, pkgs []*packages.Package) {
	seen := map[string]bool{}
	packages.Visit(pkgs, nil, func(p *packages.Package) {
		if p.Module == nil || !p.Module.Main {
			return
		}
		for i, f := range p.Syntax {
			file := p.CompiledGoFiles[i]
			if seen[file] {
				continue
			}
			seen[file] = true
			ast.Inspect(f, func(n ast.Node) bool {
				id, ok := n.(*ast.Ident)
				if !ok || id.Name == "_" {
					return true
				}
				// An embedded field is both a use of its type and a field: the type is what one looks for.
				o := p.TypesInfo.Uses[id]
				if o == nil {
					o = p.TypesInfo.Defs[id]
				}
				if o == nil {
					return true
				}
				r := map[string]any{"file": file, "at": p.Fset.PositionFor(id.Pos(), false).Offset, "name": id.Name}
				if o.Pos().IsValid() {
					d := p.Fset.PositionFor(o.Pos(), false)
					r["def"], r["line"] = d.Filename, d.Line
				}
				if pn, ok := o.(*types.PkgName); ok {
					r["def"], r["line"] = "package "+pn.Imported().Path(), 0
				} else if t := p.TypesInfo.TypeOf(id); t != nil {
					r["type"] = types.TypeString(t, func(q *types.Package) string { return q.Name() })
				}
				out.Encode(r)
				return true
			})
		}
	})
}

func main() {
	all := os.Args[1] == "-names"
	if all {
		os.Args = os.Args[1:]
	}
	const mode = packages.NeedName | packages.NeedCompiledGoFiles | packages.NeedSyntax | packages.NeedTypes | packages.NeedTypesInfo | packages.NeedImports | packages.NeedDeps | packages.NeedModule
	pkgs, err := packages.Load(&packages.Config{Mode: mode, Dir: os.Args[1], Tests: true}, os.Args[2:]...)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	w := bufio.NewWriter(os.Stdout)
	defer w.Flush()
	out := json.NewEncoder(w)
	if all {
		names(out, pkgs)
		return
	}
	packages.Visit(pkgs, nil, func(p *packages.Package) {
		for _, f := range p.CompiledGoFiles {
			out.Encode(map[string]any{"checked": f})
		}
		for _, e := range p.TypeErrors {
			at := e.Fset.PositionFor(e.Pos, false)
			out.Encode(map[string]any{"file": at.Filename, "line": at.Line, "msg": e.Msg})
		}
		for _, e := range p.Errors {
			if e.Kind == packages.ParseError || e.Kind == packages.ListError {
				out.Encode(map[string]any{"at": e.Pos, "msg": "syntax: " + e.Msg})
			}
		}
	})
}
