#!/usr/bin/env python3
"""Compiles every case with javac and compares its errors, types and definitions with the markers.

Usage: verify.py [case-directory-name ...]

`absent.txt` in a case holds sources of a library that langserve is not given, each after a line `== path.java`:
javac sees them. A `maven.compiler.release` in its pom.xml is the release javac compiles for.
"""
import os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))

# Runs javac (javax.tools, with the tree API) over the cases in one JVM. For each case it prints the error
# diagnostics, and for each queried name its type and the line of its declaration.
DRIVER = r'''
import com.sun.source.tree.*;
import com.sun.source.util.*;
import com.sun.tools.javac.tree.JCTree;
import javax.tools.*;
import javax.lang.model.element.*;
import javax.lang.model.type.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;

public class Driver {
    // argv: a plan file with "case|<dir>|<out>", "src|<relative>", "ask|<relative>|<line>|<column>" lines
    public static void main(String[] args) throws Exception {
        String dir = null, out = null, lib = "", release = "";
        List<String> sources = new ArrayList<>(), queries = new ArrayList<>();
        List<String> plan = new ArrayList<>(Files.readAllLines(Path.of(args[0])));
        plan.add("case|.|.");
        for (String line : plan) {
            String[] p = line.split("\\|", 2);
            if (p[0].equals("case")) {
                if (dir != null) run(dir, out, lib, release, sources, queries);
                String[] d = p[1].split("\\|", -1);
                dir = d[0];
                out = d[1];
                lib = d.length > 2 ? d[2] : "";
                release = d.length > 3 ? d[3] : "";
                sources.clear();
                queries.clear();
            } else if (p[0].equals("src")) sources.add(p[1]);
            else queries.add(p[1]);
        }
    }

    static void run(String dir, String out, String lib, String release, List<String> sources, List<String> queries) throws Exception {
        System.out.println("case|" + dir);
        var compiler = ToolProvider.getSystemJavaCompiler();
        var files = compiler.getStandardFileManager(null, Locale.ROOT, null);
        List<File> paths = new ArrayList<>();
        for (String s : sources) paths.add(new File(dir, s));
        var options = new ArrayList<>(List.of("-Xmaxerrs", "1000", "-proc:none", "-encoding", "utf-8", "-d", out));
        var plain = new ArrayList<>(List.of("-proc:none"));
        if (!lib.isEmpty()) { options.addAll(List.of("-sourcepath", lib)); plain.addAll(List.of("-sourcepath", lib)); }
        if (!release.isEmpty()) { options.addAll(List.of("--release", release)); plain.addAll(List.of("--release", release)); }
        DiagnosticListener<JavaFileObject> report = d -> {
            if (d.getKind() != Diagnostic.Kind.ERROR) return;
            String file = d.getSource() == null ? "" : d.getSource().getName().substring(dir.length() + 1);
            System.out.println("err|" + file + "|" + d.getLineNumber() + "|"
                    + d.getMessage(Locale.ROOT).split("\\n")[0]);
        };
        // one pass exactly as javac does it, for the errors
        var sink = new StringWriter();
        compiler.getTask(sink, files, report, options, null, files.getJavaFileObjectsFromFiles(paths)).call();
        if (queries.isEmpty()) return;
        // a second, attribution-only pass for types and declarations
        var task = (JavacTask) compiler.getTask(sink, files, d -> {}, plain, null,
                files.getJavaFileObjectsFromFiles(paths));
        List<CompilationUnitTree> all = new ArrayList<>();
        task.parse().forEach(all::add);
        task.analyze();
        var trees = Trees.instance(task);
        for (String q : queries) {
            String[] p = q.split("\\|");
            int line = Integer.parseInt(p[1]), col = Integer.parseInt(p[2]);
            String type = "?", def = "?";
            for (var unit : all) {
                if (!unit.getSourceFile().getName().equals(dir + "/" + p[0])) continue;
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
                                pos = sp.getEndPosition(unit, t)
                                        - (m.getName().contentEquals("<init>") ? 3 : m.getName().length());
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
                TypeMirror mirror = trees.getTypeMirror(typed);
                if (mirror != null) type = mirror.toString();
                var path = e == null ? null : trees.getPath(e);
                if (path != null) {
                    var cu = path.getCompilationUnit();
                    long pos = ((JCTree) path.getLeaf()).pos;
                    def = cu.getSourceFile().getName().substring(dir.length() + 1) + ":"
                            + cu.getLineMap().getLineNumber(pos);
                }
            }
            System.out.println("ans|" + q + "|" + type + "|" + def);
        }
    }
}
'''


def sources(case):
    found = []
    for base, _, names in os.walk(case):
        found += [os.path.relpath(os.path.join(base, n), case) for n in names if n.endswith(".java")]
    return sorted(found)


def absent(case, to):
    """Writes the library in `absent.txt` below `to`; empty when there is none."""
    path = os.path.join(case, "absent.txt")
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as fh:
        for part in ("\n" + fh.read()).split("\n== ")[1:]:
            name, _, text = part.partition("\n")
            os.makedirs(os.path.dirname(os.path.join(to, name)), exist_ok=True)
            with open(os.path.join(to, name), "w") as out:
                out.write(text)
    return to


def release(case):
    path = os.path.join(case, "pom.xml")
    m = os.path.exists(path) and re.search(r"<maven.compiler.(?:release|source)>(?:1\.)?(\d+)<", open(path, encoding="utf-8").read())
    return m[1] if m else ""


def markers(case, files):
    errors, types, defs = set(), [], []
    for f in files:
        above = None
        with open(os.path.join(case, f), encoding="utf-8") as fh:
            for number, line in enumerate(fh.read().split("\n"), 1):
                m = re.match(r"\s*//\s*\^ (type|def): (.*?)\s*$", line)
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
    name = re.sub(r"\b(?:[A-Za-z_]\w*\.)+(?=[A-Z])", "", name)
    return name.replace(" ", "")


def check(want, got_errors, answers):
    errors, types, defs = want
    problems, got = [], set()
    for file, line, message in got_errors:
        if not file:
            problems.append("global: " + message)
            continue
        got.add((file, line))
        if (file, line) not in errors:
            problems.append(f"unmarked: {file}:{line}: {message}")
    problems += [f"marked but silent: {f}:{n}" for f, n in sorted(errors - got)]
    for f, n, c, expected in types:
        have = answers.get(f"{f}|{n}|{c}", ["?", "?"])[0]
        if simple(have) != simple(expected):
            problems.append(f"type {f}:{n}:{c}: marker {expected}, javac {have}")
    for f, n, c, expected in defs:
        have = answers.get(f"{f}|{n}|{c}", ["?", "?"])[1]
        target = expected if ":" in expected else f"{f}:{expected}"
        if have != target:
            problems.append(f"def {f}:{n}:{c}: marker {target}, javac {have}")
    return problems


def main():
    cases = sys.argv[1:] or sorted(d for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d)))
    exports = [f"--add-exports=jdk.compiler/com.sun.tools.javac.{p}=ALL-UNNAMED" for p in ("tree", "util", "code")]
    failed, totals, wanted = 0, [0, 0, 0], {}
    with tempfile.TemporaryDirectory() as tmp:
        driver = os.path.join(tmp, "driver")
        os.makedirs(driver)
        with open(os.path.join(driver, "Driver.java"), "w") as fh:
            fh.write(DRIVER)
        subprocess.run(["javac", *exports, "-d", driver, os.path.join(driver, "Driver.java")],
                       check=True, capture_output=True)
        plan = []
        for index, name in enumerate(cases):
            case = os.path.join(ROOT, name)
            files = sources(case)
            wanted[case] = markers(case, files)
            errors, types, defs = wanted[case]
            totals = [a + b for a, b in zip(totals, map(len, wanted[case]))]
            plan.append(f"case|{case}|{os.path.join(tmp, 'out', str(index))}"
                        f"|{absent(case, os.path.join(tmp, 'lib', str(index)))}|{release(case)}")
            plan += [f"src|{f}" for f in files]
            plan += sorted({f"ask|{f}|{n}|{c}" for f, n, c, _ in types + defs})
        with open(os.path.join(tmp, "plan"), "w") as fh:
            fh.write("\n".join(plan) + "\n")
        run = subprocess.run(["java", *exports, "-cp", driver, "Driver", os.path.join(tmp, "plan")],
                             cwd=tmp, capture_output=True, text=True)
    if run.returncode:
        sys.exit("javac driver failed:\n" + run.stderr[-4000:])
    results, case = {}, None
    for line in run.stdout.split("\n"):
        kind, _, rest = line.partition("|")
        if kind == "case":
            case = rest
            results[case] = ([], {})
        elif kind == "err":
            file, number, message = rest.split("|", 2)
            results[case][0].append((file, int(number), message))
        elif kind == "ans":
            parts = rest.split("|")
            results[case][1]["|".join(parts[:3])] = parts[3:]
    for name in cases:
        case = os.path.join(ROOT, name)
        problems = check(wanted[case], *results[case])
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
