#!/usr/bin/env python3
"""Compiles every case with javac and compares its errors, types and definitions with the markers.

Usage: verify.py [case-directory-name ...]
"""
import os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
FLAGS = ["-Xmaxerrs", "1000", "-XDrawDiagnostics", "-proc:none", "-encoding", "utf-8"]

# Asks javac (tree API) for the type and the declaration behind the name at each marker.
PROBE = r'''
import com.sun.source.tree.*;
import com.sun.source.util.*;
import com.sun.tools.javac.tree.JCTree;
import javax.tools.*;
import javax.lang.model.element.*;
import javax.lang.model.type.*;
import java.util.*;

public class Probe {
    public static void main(String[] args) throws Exception {
        var compiler = ToolProvider.getSystemJavaCompiler();
        var files = compiler.getStandardFileManager(null, null, null);
        List<String> sources = new ArrayList<>(), queries = new ArrayList<>();
        for (String a : args) (a.endsWith(".java") ? sources : queries).add(a);
        var task = (JavacTask) compiler.getTask(null, files, d -> {}, List.of("-proc:none"), null,
                files.getJavaFileObjectsFromStrings(sources));
        var units = task.parse();
        List<CompilationUnitTree> all = new ArrayList<>();
        units.forEach(all::add);
        task.analyze();
        var trees = Trees.instance(task);
        for (String q : queries) {
            String[] p = q.split("\\|");
            int line = Integer.parseInt(p[1]), col = Integer.parseInt(p[2]);
            String out = "?|?";
            for (var unit : all) {
                if (!unit.getSourceFile().getName().equals(p[0])) continue;
                String text = unit.getSourceFile().getCharContent(true).toString();
                long at = unit.getLineMap().getStartPosition(line) + col;
                TreePath[] found = new TreePath[1];
                new TreePathScanner<Void, Void>() {
                    @Override public Void scan(Tree t, Void v) {
                        if (t != null) {
                            long pos = -1;
                            var sp = trees.getSourcePositions();
                            if (t instanceof IdentifierTree) pos = sp.getStartPosition(unit, t);
                            else if (t instanceof VariableTree || t instanceof MethodTree) pos = ((JCTree) t).pos;
                            else if (t instanceof MemberSelectTree m)
                                pos = sp.getEndPosition(unit, t) - m.getIdentifier().length();
                            else if (t instanceof MemberReferenceTree m)
                                pos = sp.getEndPosition(unit, t) - m.getName().length();
                            if (pos == at) found[0] = new TreePath(getCurrentPath(), t);
                        }
                        return super.scan(t, v);
                    }
                }.scan(unit, null);
                if (found[0] == null) continue;
                Element e = trees.getElement(found[0]);
                var parent = found[0].getParentPath();
                TreePath typed = found[0];
                if (parent.getLeaf() instanceof MethodInvocationTree mi && mi.getMethodSelect() == found[0].getLeaf())
                    typed = parent;
                TypeMirror type = trees.getTypeMirror(typed);
                String def = "?";
                if (e != null) {
                    var path = trees.getPath(e);
                    if (path != null) {
                        var cu = path.getCompilationUnit();
                        long pos = ((JCTree) path.getLeaf()).pos;
                        def = cu.getSourceFile().getName() + ":" + cu.getLineMap().getLineNumber(pos);
                    }
                }
                out = (type == null ? "?" : type.toString()) + "|" + def;
            }
            System.out.println(q + "|" + out);
        }
    }
}
'''


def sources(case):
    found = []
    for base, _, names in os.walk(case):
        found += [os.path.relpath(os.path.join(base, n), case) for n in names if n.endswith(".java")]
    return sorted(found)


def markers(case, files):
    errors, types, defs = set(), [], []
    for f in files:
        above = None
        with open(os.path.join(case, f), encoding="utf-8") as fh:
            for number, line in enumerate(fh.read().split("\n"), 1):
                m = re.match(r"\s*//\^ (type|def): (.*?)\s*$", line)
                if m:
                    col = line.index("^")
                    (types if m[1] == "type" else defs).append((f, above, col, m[2]))
                    continue
                above = number
                if re.search(r"//\s*ERROR\b", line):
                    errors.add((f, number))
    return errors, types, defs


def simple(name):
    """java.util.List<java.lang.String> -> List<String>."""
    name = re.sub(r"@\S+ ", "", name)
    name = re.sub(r"\b(?:[a-z_][A-Za-z0-9_]*\.)+(?=[A-Z])", "", name)
    return name.replace(" ", "")


def check(case, work, probe_dir):
    files = sources(case)
    errors, types, defs = markers(case, files)
    out = os.path.join(work, "out")
    run = subprocess.run(["javac", *FLAGS, "-d", out, *files], cwd=case, capture_output=True, text=True)
    got, problems = set(), []
    for line in run.stderr.split("\n"):
        if line.startswith("Picked up ") or not line:
            continue
        m = re.match(r"(.+?\.java):(\d+):\d+: compiler\.err\.(.*)", line)
        if m:
            got.add((os.path.normpath(m[1]), int(m[2])))
            if (os.path.normpath(m[1]), int(m[2])) not in errors:
                problems.append("unmarked: " + line)
        elif re.match(r"(error: )?compiler\.err\.", line) or line.startswith("error:"):
            problems.append("global: " + line)
    for f, n in sorted(errors - got):
        problems.append(f"marked but silent: {f}:{n}")
    if run.returncode and not got and not problems:
        problems.append("javac failed: " + run.stderr)
    if types or defs:
        queries = sorted({f"{f}|{n}|{c}" for f, n, c, _ in types + defs})
        probe = subprocess.run(["java", "-cp", probe_dir, "Probe", *files, *queries],
                               cwd=case, capture_output=True, text=True)
        answers = {}
        for line in probe.stdout.split("\n"):
            parts = line.split("|")
            if len(parts) == 5:
                answers["|".join(parts[:3])] = parts[3:]
        for f, n, c, want in types:
            have = answers.get(f"{f}|{n}|{c}", ["?", "?"])[0]
            if simple(have) != simple(want):
                problems.append(f"type {f}:{n}:{c}: marker {want}, javac {have}")
        for f, n, c, want in defs:
            have = answers.get(f"{f}|{n}|{c}", ["?", "?"])[1]
            target = want if ":" in want else f"{f}:{want}"
            if have != target:
                problems.append(f"def {f}:{n}:{c}: marker {target}, javac {have}")
    return problems, len(errors), len(types), len(defs)


def main():
    cases = sys.argv[1:] or sorted(d for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d)))
    failed, totals = 0, [0, 0, 0]
    exports = [f"--add-exports=jdk.compiler/com.sun.tools.javac.{p}=ALL-UNNAMED" for p in ("tree", "util", "code")]
    with tempfile.TemporaryDirectory() as tmp:
        probe_dir = os.path.join(tmp, "probe")
        os.makedirs(probe_dir)
        with open(os.path.join(probe_dir, "Probe.java"), "w") as fh:
            fh.write(PROBE)
        subprocess.run(["javac", *exports, "-d", probe_dir, os.path.join(probe_dir, "Probe.java")],
                       check=True, capture_output=True)
        for name in cases:
            with tempfile.TemporaryDirectory(dir=tmp) as work:
                problems, *counts = check(os.path.join(ROOT, name), work, probe_dir)
            totals = [a + b for a, b in zip(totals, counts)]
            if problems:
                failed += 1
                print(f"FAIL {name}")
                for p in problems:
                    print("  " + p)
    print(f"{len(cases)} projects, {failed} failing; {totals[0]} expected errors, "
          f"{totals[1]} type markers, {totals[2]} def markers")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
