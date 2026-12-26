import com.sun.source.tree.*;
import com.sun.source.util.*;
import com.sun.tools.javac.code.Flags;
import com.sun.tools.javac.tree.JCTree;
import java.io.*;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import javax.lang.model.element.*;
import javax.lang.model.type.*;
import javax.lang.model.util.Elements;
import javax.tools.*;

/**
 * Emits one compact JSON object per line to stdout for every resolved identifier
 * in the picked Java files:
 *   {"file": "<real_abs_path>", "at": <utf8_byte_offset>, "name": "<ident>", "def": "<def>", "line": <line>, "type": "<type>"}
 *
 * Usage:
 *   java -Xmx3g \
 *     --add-exports=jdk.compiler/com.sun.source.util=ALL-UNNAMED \
 *     --add-exports=jdk.compiler/com.sun.tools.javac.tree=ALL-UNNAMED \
 *     --add-exports=jdk.compiler/com.sun.tools.javac.code=ALL-UNNAMED \
 *     --add-exports=jdk.compiler/com.sun.tools.javac.util=ALL-UNNAMED \
 *     tests/parity/java/Names.java RELEASE CLASSPATH PICK_LIST_FILE < ALL_SOURCES_LIST
 */
public class Names {
    private static final Set<String> SKIP_IDENTS = Set.of("this", "super", "true", "false", "null");
    private static final Set<String> CLASS_KEYWORDS = Set.of("class", "interface", "enum", "record");

    private record Entry(String file, int at, String name, String def, int line, String type, boolean isDef) {}

    public static void main(String[] args) throws Exception {
        if (args.length < 3) {
            System.err.println("Usage: java ... Names.java RELEASE CLASSPATH PICK_LIST_FILE < ALL_SOURCES_LIST");
            System.exit(2);
        }
        String release = args[0];
        String classpath = args[1];
        Path pickListPath = Path.of(args[2]);

        List<Path> allSources = new ArrayList<>();
        try (BufferedReader br = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
            String line;
            while ((line = br.readLine()) != null) {
                line = line.trim();
                if (!line.isEmpty()) allSources.add(Path.of(line));
            }
        }

        Set<String> picked = new HashSet<>();
        for (String line : Files.readAllLines(pickListPath, StandardCharsets.UTF_8)) {
            line = line.trim();
            if (!line.isEmpty()) picked.add(Path.of(line).toRealPath().toString());
        }

        Path tmpDir = Files.createTempDirectory("parity-names-");
        try {
            run(release, classpath, allSources, picked, tmpDir);
        } finally {
            deleteRecursively(tmpDir);
        }
    }

    private static void run(String release, String classpath, List<Path> allSources, Set<String> picked, Path tmpDir)
            throws IOException {
        JavaCompiler javac = ToolProvider.getSystemJavaCompiler();
        int[] errorCount = {0};
        DiagnosticListener<JavaFileObject> diagListener = d -> {
            if (d.getKind() == Diagnostic.Kind.ERROR) errorCount[0]++;
        };

        try (StandardJavaFileManager fm = javac.getStandardFileManager(diagListener, Locale.ROOT, StandardCharsets.UTF_8)) {
            List<String> options = new ArrayList<>(List.of(
                "-proc:none",
                "-implicit:none",
                "-nowarn",
                "--release", release,
                "-XDshould-stop.ifError=FLOW",
                "-Xmaxerrs", "1000000",
                "-d", tmpDir.toString()
            ));
            if (!classpath.isEmpty()) {
                options.add("-cp");
                options.add(classpath);
            }

            Iterable<? extends JavaFileObject> units = fm.getJavaFileObjectsFromPaths(allSources);
            JavacTask task = (JavacTask) javac.getTask(null, fm, diagListener, options, null, units);
            Trees trees = Trees.instance(task);
            Elements elements = task.getElements();
            SourcePositions sp = trees.getSourcePositions();

            Iterable<? extends CompilationUnitTree> parsed = task.parse();
            task.analyze();

            Map<URI, String> realPathCache = new HashMap<>();
            Map<CompilationUnitTree, CharSequence> contentCache = new IdentityHashMap<>();
            Map<CompilationUnitTree, int[]> byteMapCache = new IdentityHashMap<>();

            Collector collector = new Collector(trees, elements, sp, realPathCache, contentCache, byteMapCache);

            BufferedWriter out = new BufferedWriter(new OutputStreamWriter(System.out, StandardCharsets.UTF_8), 1 << 16);
            int pickedSeen = 0;
            int totalEmitted = 0;

            for (CompilationUnitTree cu : parsed) {
                String realPath = realPathOf(cu.getSourceFile().toUri(), realPathCache);
                if (!picked.contains(realPath)) continue;
                pickedSeen++;

                CharSequence content = getContent(cu, contentCache);
                if (content == null) continue;
                int[] charToByte = getByteMap(cu, content, byteMapCache);

                Map<Integer, Entry> entries = new TreeMap<>();
                collector.scanFile(cu, realPath, content, charToByte, entries);

                for (Entry e : entries.values()) {
                    writeJsonLine(out, e);
                    totalEmitted++;
                }
            }
            out.flush();

            System.err.printf(Locale.ROOT,
                "Names: javac_errors=%d picked_files=%d/%d emitted=%d capture_types=%d skipped_mismatch=%d%n",
                errorCount[0], pickedSeen, picked.size(), totalEmitted,
                collector.captureCount, collector.mismatchCount);
            if (!collector.captureSamples.isEmpty()) {
                System.err.println("  capture samples: " + collector.captureSamples);
            }
            if (!collector.mismatchSamples.isEmpty()) {
                System.err.println("  mismatch samples: " + collector.mismatchSamples);
            }
        }
    }

    private static final class Collector extends TreePathScanner<Void, Void> {
        private final Trees trees;
        private final Elements elements;
        private final SourcePositions sp;
        private final Map<URI, String> realPathCache;
        private final Map<CompilationUnitTree, CharSequence> contentCache;
        private final Map<CompilationUnitTree, int[]> byteMapCache;

        private CompilationUnitTree cu;
        private String file;
        private CharSequence content;
        private int[] charToByte;
        private Map<Integer, Entry> entries;

        int captureCount = 0;
        final List<String> captureSamples = new ArrayList<>();
        int mismatchCount = 0;
        final List<String> mismatchSamples = new ArrayList<>();

        Collector(Trees trees, Elements elements, SourcePositions sp,
                  Map<URI, String> realPathCache,
                  Map<CompilationUnitTree, CharSequence> contentCache,
                  Map<CompilationUnitTree, int[]> byteMapCache) {
            this.trees = trees;
            this.elements = elements;
            this.sp = sp;
            this.realPathCache = realPathCache;
            this.contentCache = contentCache;
            this.byteMapCache = byteMapCache;
        }

        void scanFile(CompilationUnitTree cu, String file, CharSequence content, int[] charToByte,
                      Map<Integer, Entry> entries) {
            this.cu = cu;
            this.file = file;
            this.content = content;
            this.charToByte = charToByte;
            this.entries = entries;
            scan(cu, null);
        }

        @Override
        public Void visitPackage(PackageTree node, Void p) {
            // Only visit annotations on package declaration, skip package name identifiers.
            return scan(node.getAnnotations(), p);
        }

        @Override
        public Void visitIdentifier(IdentifierTree node, Void p) {
            String name = node.getName().toString();
            if (name.isEmpty() || SKIP_IDENTS.contains(name)) return null;
            TreePath path = getCurrentPath();
            Tree parent = path.getParentPath() != null ? path.getParentPath().getLeaf() : null;
            // Skip `var` in local variable / lambda parameter type positions.
            if (parent instanceof VariableTree vt && vt.getType() == node && "var".equals(name)) {
                return null;
            }
            int pos = startPos(cu, node, sp);
            if (pos < 0 && node instanceof JCTree jc) pos = jc.pos;
            if (!matchesIdent(content, pos, name)) {
                if (parent instanceof AssignmentTree at && at.getVariable() == node
                        && path.getParentPath().getParentPath() != null
                        && path.getParentPath().getParentPath().getLeaf() instanceof AnnotationTree) {
                    return null;
                }
                noteMismatch(name, pos, "ident");
                return null;
            }
            emit(path, pos, name, false);
            return null;
        }

        @Override
        public Void visitMemberSelect(MemberSelectTree node, Void p) {
            // Visit expression first, then the selected member name.
            scan(node.getExpression(), p);
            String name = node.getIdentifier().toString();
            if (name.isEmpty() || "class".equals(name) || "this".equals(name) || "super".equals(name) || "*".equals(name)) {
                return null;
            }
            int pos = findTrailingIdentPos(content, sp.getStartPosition(cu, node), sp.getEndPosition(cu, node), name);
            if (pos < 0) {
                noteMismatch(name, (int) sp.getEndPosition(cu, node), "select");
                return null;
            }
            emit(getCurrentPath(), pos, name, false);
            return null;
        }

        @Override
        public Void visitMemberReference(MemberReferenceTree node, Void p) {
            scan(node.getQualifierExpression(), p);
            scan(node.getTypeArguments(), p);
            if (node.getMode() == MemberReferenceTree.ReferenceMode.NEW) return null;
            String name = node.getName().toString();
            if (name.isEmpty() || "<init>".equals(name)) return null;
            int pos = findTrailingIdentPos(content, sp.getStartPosition(cu, node), sp.getEndPosition(cu, node), name);
            if (pos < 0) {
                noteMismatch(name, (int) sp.getEndPosition(cu, node), "mref");
                return null;
            }
            emit(getCurrentPath(), pos, name, false);
            return null;
        }

        @Override
        public Void visitClass(ClassTree node, Void p) {
            String name = node.getSimpleName().toString();
            if (!name.isEmpty()) {
                int pos = findClassDeclNamePos(cu, node, content, name, sp);
                if (pos >= 0) {
                    emit(getCurrentPath(), pos, name, true);
                } else {
                    noteMismatch(name, startPos(cu, node, sp), "class");
                }
            } else {
                // Skip synthetic extends/implements clause on anonymous enum constant class bodies.
                TreePath pp = getCurrentPath().getParentPath();
                if (pp != null && pp.getLeaf() instanceof NewClassTree) {
                    TreePath gpp = pp.getParentPath();
                    if (gpp != null && gpp.getLeaf() instanceof JCTree.JCVariableDecl vd
                            && (vd.mods.flags & Flags.ENUM) != 0) {
                        return scan(node.getMembers(), p);
                    }
                }
            }
            return super.visitClass(node, p);
        }

        @Override
        public Void visitMethod(MethodTree node, Void p) {
            if (node instanceof JCTree.JCMethodDecl md) {
                long flags = md.mods.flags;
                if ((flags & (Flags.SYNTHETIC | Flags.GENERATEDCONSTR | Flags.MANDATED)) != 0) {
                    return null;
                }
            }
            String rawName = node.getName().toString();
            boolean isCtor = "<init>".equals(rawName);
            String name = rawName;
            if (isCtor) {
                TreePath parent = getCurrentPath().getParentPath();
                if (parent != null && parent.getLeaf() instanceof ClassTree ct) {
                    name = ct.getSimpleName().toString();
                } else {
                    name = "";
                }
            }
            if (!name.isEmpty() && !"<clinit>".equals(name)) {
                int pos = findMethodDeclNamePos(cu, node, content, name, isCtor, sp);
                if (pos >= 0) {
                    emit(getCurrentPath(), pos, name, true);
                } else {
                    noteMismatch(name, startPos(cu, node, sp), isCtor ? "ctor" : "method");
                }
            }
            return super.visitMethod(node, p);
        }

        @Override
        public Void visitVariable(VariableTree node, Void p) {
            boolean isSynthetic = false;
            boolean isEnumConst = false;
            boolean isImplicitLambdaParam = false;
            if (node instanceof JCTree.JCVariableDecl vd) {
                long flags = vd.mods.flags;
                isSynthetic = (flags & Flags.SYNTHETIC) != 0;
                isEnumConst = (flags & Flags.ENUM) != 0;
                if (isSynthetic) return null;
                // Detect implicit lambda parameter whose synthetic vartype shares the variable's pos or is absent.
                if ((flags & Flags.PARAMETER) != 0 && vd.vartype != null) {
                    TreePath parent = getCurrentPath().getParentPath();
                    if (parent != null && parent.getLeaf() instanceof LambdaExpressionTree) {
                        int typeStart = startPos(cu, vd.vartype, sp);
                        int typeEnd = (int) sp.getEndPosition(cu, vd.vartype);
                        if (typeStart < 0 || typeEnd < 0 || typeStart == vd.pos) {
                            isImplicitLambdaParam = true;
                        }
                    }
                }
            }
            String name = node.getName().toString();
            if (!name.isEmpty() && !"_".equals(name)) {
                int pos = findVariableDeclNamePos(cu, node, content, name, sp);
                if (pos >= 0) {
                    emit(getCurrentPath(), pos, name, true);
                } else {
                    noteMismatch(name, startPos(cu, node, sp), "var");
                }
            }
            // Visit children explicitly to avoid synthetic enum init / implicit lambda vartype / record synthetic type.
            scan(node.getModifiers(), p);
            if (!isImplicitLambdaParam && !isEnumConst) {
                scan(node.getType(), p);
            }
            scan(node.getNameExpression(), p);
            if (isEnumConst) {
                // Only visit explicit arguments and body of enum constants, skipping the synthetic type identifier.
                // task.analyze() does not run Lower, so nc.getArguments() contains only the source arguments.
                if (node.getInitializer() instanceof NewClassTree nc) {
                    scan(nc.getArguments(), p);
                    if (nc.getClassBody() != null) {
                        scan(nc.getClassBody(), p);
                    }
                }
            } else {
                scan(node.getInitializer(), p);
            }
            return null;
        }

        @Override
        public Void visitTypeParameter(TypeParameterTree node, Void p) {
            String name = node.getName().toString();
            if (!name.isEmpty()) {
                int pos = findTypeParamDeclNamePos(cu, node, content, name, sp);
                if (pos >= 0) {
                    emit(getCurrentPath(), pos, name, true);
                } else {
                    noteMismatch(name, startPos(cu, node, sp), "tparam");
                }
            }
            return super.visitTypeParameter(node, p);
        }

        @Override
        public Void visitLabeledStatement(LabeledStatementTree node, Void p) {
            // Labels are not elements; only scan the body statement.
            return scan(node.getStatement(), p);
        }

        @Override
        public Void visitBreak(BreakTree node, Void p) {
            return null;
        }

        @Override
        public Void visitContinue(ContinueTree node, Void p) {
            return null;
        }

        private void emit(TreePath path, int charPos, String name, boolean isDef) {
            if (charPos < 0 || charPos >= content.length()) return;
            if (!matchesIdent(content, charPos, name)) {
                noteMismatch(name, charPos, "emit");
                return;
            }
            Element el = trees.getElement(path);
            if (el == null || el instanceof PackageElement || el.getKind() == ElementKind.MODULE) return;

            TreePath ncPath = enclosingNewClassForIdent(path);
            if (ncPath != null) {
                Element ctorEl = trees.getElement(ncPath);
                if (ctorEl != null && ctorEl.getKind() == ElementKind.CONSTRUCTOR) {
                    TreePath ctorPath = trees.getPath(ctorEl);
                    if (ctorPath != null && ctorPath.getLeaf() instanceof JCTree.JCMethodDecl md
                            && (md.mods.flags & (Flags.SYNTHETIC | Flags.GENERATEDCONSTR | Flags.MANDATED)) == 0) {
                        el = ctorEl;
                    }
                }
            }

            String def = "";
            int defLine = 0;
            TreePath declPath = trees.getPath(el);
            if (declPath != null) {
                CompilationUnitTree targetCu = declPath.getCompilationUnit();
                def = realPathOf(targetCu.getSourceFile().toUri(), realPathCache);
                CharSequence targetContent = getContent(targetCu, contentCache);
                if (targetContent != null) {
                    int declPos = findElementDeclNamePos(targetCu, declPath, el, targetContent, sp);
                    if (declPos >= 0) {
                        LineMap lm = targetCu.getLineMap();
                        if (lm != null) defLine = (int) lm.getLineNumber(declPos);
                    }
                }
            } else {
                TypeElement top = enclosingTopLevel(el);
                if (top != null) {
                    def = "class " + elements.getBinaryName(top).toString().replace('.', '/');
                    defLine = 0;
                }
            }

            String typeStr = formatType(typeFor(path, el));
            int byteAt = charToByte[charPos];
            Entry next = new Entry(file, byteAt, name, def, defLine, typeStr, isDef);
            Entry prev = entries.get(byteAt);
            if (prev == null || (prev.isDef && !isDef)) {
                entries.put(byteAt, next);
            }
        }

        private TypeMirror typeFor(TreePath path, Element el) {
            Tree leaf = path.getLeaf();
            TreePath parentPath = path.getParentPath();
            Tree parent = parentPath != null ? parentPath.getLeaf() : null;

            if (parent instanceof MethodInvocationTree mi && mi.getMethodSelect() == leaf) {
                return trees.getTypeMirror(parentPath);
            }
            TreePath ncPath = enclosingNewClassForIdent(path);
            if (ncPath != null) {
                return trees.getTypeMirror(ncPath);
            }
            if (leaf instanceof MethodTree) {
                if (el.getKind() == ElementKind.CONSTRUCTOR) return null;
                TypeMirror m = trees.getTypeMirror(path);
                if (m instanceof ExecutableType et) return et.getReturnType();
                return null;
            }
            if (parent instanceof AssignmentTree at && at.getVariable() == leaf
                    && parentPath.getParentPath() != null
                    && parentPath.getParentPath().getLeaf() instanceof AnnotationTree) {
                TypeMirror m = trees.getTypeMirror(path);
                if (m instanceof ExecutableType et) return et.getReturnType();
            }
            return trees.getTypeMirror(path);
        }

        private static TreePath enclosingNewClassForIdent(TreePath path) {
            Tree curr = path.getLeaf();
            TreePath p = path.getParentPath();
            while (p != null) {
                Tree parent = p.getLeaf();
                if (parent instanceof NewClassTree nc && nc.getIdentifier() == curr) {
                    return p;
                }
                if (parent instanceof ParameterizedTypeTree pt && pt.getType() == curr) {
                    curr = pt;
                    p = p.getParentPath();
                    continue;
                }
                if (parent instanceof AnnotatedTypeTree at && at.getUnderlyingType() == curr) {
                    curr = at;
                    p = p.getParentPath();
                    continue;
                }
                break;
            }
            return null;
        }

        private String formatType(TypeMirror t) {
            if (t == null) return "";
            return switch (t.getKind()) {
                case ERROR, NONE, PACKAGE, MODULE, OTHER, EXECUTABLE -> "";
                default -> {
                    String raw = t.toString();
                    String cleaned = stripTypeAnnotations(raw);
                    if (cleaned.contains("capture#")) {
                        captureCount++;
                        if (captureSamples.size() < 5) captureSamples.add(cleaned);
                    }
                    yield cleaned;
                }
            };
        }

        private void noteMismatch(String name, int pos, String kind) {
            mismatchCount++;
            if (mismatchSamples.size() < 8) {
                String slice = "";
                if (pos >= 0 && pos < content.length()) {
                    int end = Math.min(content.length(), pos + Math.max(name.length(), 16));
                    slice = content.subSequence(pos, end).toString().replace("\n", "\\n").replace("\r", "\\r");
                }
                mismatchSamples.add(kind + ":" + file + "@" + pos + " want='" + name + "' got='" + slice + "'");
            }
        }
    }

    private static TypeElement enclosingTopLevel(Element e) {
        Element cur = e;
        while (cur != null) {
            if (cur instanceof TypeElement te) {
                Element enc = te.getEnclosingElement();
                if (enc == null || enc instanceof PackageElement || enc.getKind() == ElementKind.MODULE) {
                    return te;
                }
                cur = enc;
            } else {
                cur = cur.getEnclosingElement();
            }
        }
        return null;
    }

    private static int findElementDeclNamePos(CompilationUnitTree cu, TreePath declPath, Element el,
                                              CharSequence content, SourcePositions sp) {
        Tree leaf = declPath.getLeaf();
        if (leaf instanceof ClassTree ct) {
            String name = ct.getSimpleName().toString();
            int pos = findClassDeclNamePos(cu, ct, content, name, sp);
            if (pos >= 0) return pos;
        } else if (leaf instanceof MethodTree mt) {
            boolean isCtor = el.getKind() == ElementKind.CONSTRUCTOR || "<init>".equals(mt.getName().toString());
            String name = isCtor ? el.getEnclosingElement().getSimpleName().toString() : mt.getName().toString();
            int pos = findMethodDeclNamePos(cu, mt, content, name, isCtor, sp);
            if (pos >= 0) return pos;
        } else if (leaf instanceof VariableTree vt) {
            String name = vt.getName().toString();
            int pos = findVariableDeclNamePos(cu, vt, content, name, sp);
            if (pos >= 0) return pos;
        } else if (leaf instanceof TypeParameterTree tp) {
            String name = tp.getName().toString();
            int pos = findTypeParamDeclNamePos(cu, tp, content, name, sp);
            if (pos >= 0) return pos;
        }
        int start = startPos(cu, leaf, sp);
        if (start >= 0) return start;
        if (leaf instanceof JCTree jc) return jc.pos;
        return -1;
    }

    private static int findClassDeclNamePos(CompilationUnitTree cu, ClassTree node, CharSequence content,
                                            String name, SourcePositions sp) {
        if (name.isEmpty()) return -1;
        if (node instanceof JCTree.JCClassDecl cd && matchesIdent(content, cd.pos, name)) {
            return cd.pos;
        }
        int start = node instanceof JCTree.JCClassDecl cd && cd.pos >= 0 ? cd.pos : startPos(cu, node, sp);
        int end = (int) sp.getEndPosition(cu, node);
        if (start < 0) return -1;
        int limit = end > start ? end : content.length();

        int i = start;
        if (node.getModifiers() != null) {
            int modEnd = (int) sp.getEndPosition(cu, node.getModifiers());
            if (modEnd > i && modEnd <= limit) i = modEnd;
        }
        while (i < limit) {
            i = skipWsComments(content, i, limit);
            if (i >= limit) break;
            char c = content.charAt(i);
            if (c == '@') {
                // Skip `@interface` or annotation.
                i++;
                i = skipWsComments(content, i, limit);
                int tokStart = i;
                while (i < limit && Character.isJavaIdentifierPart(content.charAt(i))) i++;
                String kw = content.subSequence(tokStart, i).toString();
                if ("interface".equals(kw)) {
                    i = skipWsComments(content, i, limit);
                    return matchesIdent(content, i, name) ? i : -1;
                }
                i = skipAnnotationTail(content, i, limit);
                continue;
            }
            if (Character.isJavaIdentifierStart(c)) {
                int tokStart = i;
                while (i < limit && Character.isJavaIdentifierPart(content.charAt(i))) i++;
                String kw = content.subSequence(tokStart, i).toString();
                if (CLASS_KEYWORDS.contains(kw)) {
                    i = skipWsComments(content, i, limit);
                    return matchesIdent(content, i, name) ? i : -1;
                }
                continue;
            }
            if (c == '{') break;
            i++;
        }
        return -1;
    }

    private static int findMethodDeclNamePos(CompilationUnitTree cu, MethodTree node, CharSequence content,
                                             String name, boolean isCtor, SourcePositions sp) {
        if (name.isEmpty()) return -1;
        if (node instanceof JCTree.JCMethodDecl md && matchesIdent(content, md.pos, name)) {
            return md.pos;
        }
        int start = startPos(cu, node, sp);
        int end = (int) sp.getEndPosition(cu, node);
        if (start < 0) return -1;
        int limit = end > start ? end : content.length();

        int i = start;
        if (node.getModifiers() != null) {
            int modEnd = (int) sp.getEndPosition(cu, node.getModifiers());
            if (modEnd > i && modEnd <= limit) i = modEnd;
        }
        if (!isCtor && node.getReturnType() != null) {
            int retEnd = (int) sp.getEndPosition(cu, node.getReturnType());
            if (retEnd > i && retEnd <= limit) i = retEnd;
        }
        i = skipWsComments(content, i, limit);
        if (matchesIdent(content, i, name)) return i;
        // Fallback: scan forward up to '(' or '{' for the exact identifier.
        return scanForwardForIdent(content, i, limit, name, true);
    }

    private static int findVariableDeclNamePos(CompilationUnitTree cu, VariableTree node, CharSequence content,
                                               String name, SourcePositions sp) {
        if (name.isEmpty()) return -1;
        if (node instanceof JCTree.JCVariableDecl vd && matchesIdent(content, vd.pos, name)) {
            return vd.pos;
        }
        int start = startPos(cu, node, sp);
        int end = (int) sp.getEndPosition(cu, node);
        if (start < 0) return -1;
        int limit = end > start ? end : content.length();

        int i = start;
        if (node.getModifiers() != null) {
            int modEnd = (int) sp.getEndPosition(cu, node.getModifiers());
            if (modEnd > i && modEnd <= limit) i = modEnd;
        }
        if (node.getType() != null) {
            int typeStart = startPos(cu, node.getType(), sp);
            int typeEnd = (int) sp.getEndPosition(cu, node.getType());
            if (typeEnd > i && typeEnd <= limit && typeStart != start) {
                // Guard against C-style array `int x[]` where typeEnd sits past `x`.
                int next = skipWsComments(content, typeEnd, limit);
                if (matchesIdent(content, next, name)) return next;
            }
        }
        return scanForwardForIdent(content, i, limit, name, false);
    }

    private static int findTypeParamDeclNamePos(CompilationUnitTree cu, TypeParameterTree node, CharSequence content,
                                                String name, SourcePositions sp) {
        if (name.isEmpty()) return -1;
        if (node instanceof JCTree.JCTypeParameter tp && matchesIdent(content, tp.pos, name)) {
            return tp.pos;
        }
        int start = startPos(cu, node, sp);
        int end = (int) sp.getEndPosition(cu, node);
        if (start < 0) return -1;
        int limit = end > start ? end : content.length();
        return scanForwardForIdent(content, start, limit, name, false);
    }

    private static int scanForwardForIdent(CharSequence content, int start, int limit, String name, boolean stopAtOpenParen) {
        int i = start;
        int angle = 0;
        int paren = 0;
        while (i < limit) {
            i = skipWsComments(content, i, limit);
            if (i >= limit) break;
            char c = content.charAt(i);
            if (c == '@' && angle == 0 && paren == 0) {
                i++;
                i = skipWsComments(content, i, limit);
                while (i < limit && Character.isJavaIdentifierPart(content.charAt(i))) i++;
                i = skipAnnotationTail(content, i, limit);
                continue;
            }
            if (c == '<') { angle++; i++; continue; }
            if (c == '>') { if (angle > 0) angle--; i++; continue; }
            if (c == '(') {
                if (stopAtOpenParen && angle == 0 && paren == 0) break;
                paren++;
                i++;
                continue;
            }
            if (c == ')') { if (paren > 0) paren--; i++; continue; }
            if (c == '{' || c == ';' || c == '=') break;
            if (angle == 0 && paren == 0 && Character.isJavaIdentifierStart(c)) {
                int tokStart = i;
                while (i < limit && Character.isJavaIdentifierPart(content.charAt(i))) i++;
                if (i - tokStart == name.length() && content.subSequence(tokStart, i).toString().equals(name)) {
                    return tokStart;
                }
                continue;
            }
            i++;
        }
        return -1;
    }

    private static int skipAnnotationTail(CharSequence content, int i, int limit) {
        while (i < limit) {
            int next = skipWsComments(content, i, limit);
            if (next < limit && content.charAt(next) == '.') {
                i = skipWsComments(content, next + 1, limit);
                while (i < limit && Character.isJavaIdentifierPart(content.charAt(i))) i++;
                continue;
            }
            if (next < limit && content.charAt(next) == '(') {
                return skipBalanced(content, next, limit, '(', ')');
            }
            return next;
        }
        return i;
    }

    private static int skipBalanced(CharSequence s, int start, int limit, char open, char close) {
        int i = start;
        int depth = 0;
        while (i < limit) {
            char c = s.charAt(i);
            if (c == '"' || c == '\'') {
                i = skipStringOrChar(s, i, limit);
                continue;
            }
            if (c == '/' && i + 1 < limit && (s.charAt(i + 1) == '/' || s.charAt(i + 1) == '*')) {
                i = skipWsComments(s, i, limit);
                continue;
            }
            if (c == open) depth++;
            else if (c == close) {
                depth--;
                if (depth == 0) return i + 1;
            }
            i++;
        }
        return limit;
    }

    private static int skipStringOrChar(CharSequence s, int start, int limit) {
        char q = s.charAt(start);
        if (q == '"' && start + 2 < limit && s.charAt(start + 1) == '"' && s.charAt(start + 2) == '"') {
            int i = start + 3;
            while (i + 2 < limit) {
                if (s.charAt(i) == '\\') { i += 2; continue; }
                if (s.charAt(i) == '"' && s.charAt(i + 1) == '"' && s.charAt(i + 2) == '"') return i + 3;
                i++;
            }
            return limit;
        }
        int i = start + 1;
        while (i < limit) {
            char c = s.charAt(i);
            if (c == '\\') { i += 2; continue; }
            if (c == q) return i + 1;
            i++;
        }
        return limit;
    }

    private static int skipWsComments(CharSequence s, int i, int limit) {
        while (i < limit) {
            char c = s.charAt(i);
            if (Character.isWhitespace(c)) {
                i++;
            } else if (c == '/' && i + 1 < limit && s.charAt(i + 1) == '/') {
                i += 2;
                while (i < limit && s.charAt(i) != '\n') i++;
            } else if (c == '/' && i + 1 < limit && s.charAt(i + 1) == '*') {
                i += 2;
                while (i + 1 < limit && !(s.charAt(i) == '*' && s.charAt(i + 1) == '/')) i++;
                i = i + 1 < limit ? i + 2 : limit;
            } else {
                break;
            }
        }
        return i;
    }

    private static int findTrailingIdentPos(CharSequence content, long startL, long endL, String name) {
        int end = (int) endL;
        int start = Math.max(0, (int) startL);
        if (end < 0 || end > content.length()) end = content.length();
        // Fast path: end points immediately after the identifier.
        if (end >= name.length() && matchesIdent(content, end - name.length(), name)) {
            return end - name.length();
        }
        // Skip trailing whitespace and block comments backwards.
        int i = end;
        while (i > start) {
            while (i > start && Character.isWhitespace(content.charAt(i - 1))) i--;
            if (i >= 2 && content.charAt(i - 1) == '/' && content.charAt(i - 2) == '*') {
                int j = i - 2;
                while (j >= 2 && !(content.charAt(j - 2) == '/' && content.charAt(j - 1) == '*')) j--;
                if (j >= 2) {
                    i = j - 2;
                    continue;
                }
            }
            break;
        }
        int pos = i - name.length();
        if (pos >= start && matchesIdent(content, pos, name)) return pos;
        return -1;
    }

    private static int startPos(CompilationUnitTree cu, Tree node, SourcePositions sp) {
        long p = sp.getStartPosition(cu, node);
        return p >= 0 ? (int) p : -1;
    }

    private static boolean matchesIdent(CharSequence s, int pos, String name) {
        int len = name.length();
        if (len == 0 || pos < 0 || pos + len > s.length()) return false;
        for (int i = 0; i < len; i++) {
            if (s.charAt(pos + i) != name.charAt(i)) return false;
        }
        if (pos > 0 && Character.isJavaIdentifierPart(s.charAt(pos - 1))) return false;
        if (pos + len < s.length() && Character.isJavaIdentifierPart(s.charAt(pos + len))) return false;
        return true;
    }

    private static String stripTypeAnnotations(String s) {
        if (s.indexOf('@') < 0) return s;
        StringBuilder out = new StringBuilder(s.length());
        int n = s.length();
        int i = 0;
        while (i < n) {
            char c = s.charAt(i);
            if (c == '@') {
                i++;
                while (i < n && (Character.isJavaIdentifierPart(s.charAt(i)) || s.charAt(i) == '.')) i++;
                while (i < n && Character.isWhitespace(s.charAt(i))) i++;
                if (i < n && s.charAt(i) == '(') {
                    i = skipBalanced(s, i, n, '(', ')');
                }
                while (i < n && Character.isWhitespace(s.charAt(i))) i++;
                continue;
            }
            if (Character.isWhitespace(c)) {
                int j = i;
                while (j < n && Character.isWhitespace(s.charAt(j))) j++;
                char prev = out.length() > 0 ? out.charAt(out.length() - 1) : 0;
                char next = j < n ? s.charAt(j) : 0;
                // Preserve single space between identifier/type tokens, collapse elsewhere.
                if (prev != 0 && next != 0 && prev != '(' && prev != '<' && prev != '.' && prev != '['
                        && next != ')' && next != '>' && next != ',' && next != '[' && next != '.') {
                    out.append(' ');
                }
                i = j;
                continue;
            }
            out.append(c);
            i++;
        }
        return out.toString().trim();
    }

    private static int[] buildCharToByte(CharSequence s) {
        int n = s.length();
        int[] map = new int[n + 1];
        int b = 0;
        for (int i = 0; i < n; ) {
            map[i] = b;
            int cp = Character.codePointAt(s, i);
            int chars = Character.charCount(cp);
            if (cp <= 0x7F) {
                b += 1;
            } else if (cp <= 0x7FF) {
                b += 2;
            } else if (cp <= 0xFFFF) {
                b += 3;
            } else {
                b += 4;
                if (i + 1 < n) map[i + 1] = map[i];
            }
            i += chars;
        }
        map[n] = b;
        return map;
    }

    private static CharSequence getContent(CompilationUnitTree cu, Map<CompilationUnitTree, CharSequence> cache) {
        if (cache.containsKey(cu)) return cache.get(cu);
        try {
            CharSequence c = cu.getSourceFile().getCharContent(true);
            cache.put(cu, c);
            return c;
        } catch (IOException e) {
            cache.put(cu, null);
            return null;
        }
    }

    private static int[] getByteMap(CompilationUnitTree cu, CharSequence content, Map<CompilationUnitTree, int[]> cache) {
        int[] m = cache.get(cu);
        if (m == null) {
            m = buildCharToByte(content);
            cache.put(cu, m);
        }
        return m;
    }

    private static String realPathOf(URI uri, Map<URI, String> cache) {
        String cached = cache.get(uri);
        if (cached != null) return cached;
        String res;
        try {
            res = Path.of(uri).toRealPath().toString();
        } catch (Exception e) {
            res = uri.getPath() != null ? uri.getPath() : uri.toString();
        }
        cache.put(uri, res);
        return res;
    }

    private static void writeJsonLine(BufferedWriter out, Entry e) throws IOException {
        out.write("{\"file\":\"");
        writeJsonString(out, e.file);
        out.write("\",\"at\":");
        out.write(Integer.toString(e.at));
        out.write(",\"name\":\"");
        writeJsonString(out, e.name);
        out.write("\",\"def\":\"");
        writeJsonString(out, e.def);
        out.write("\",\"line\":");
        out.write(Integer.toString(e.line));
        out.write(",\"type\":\"");
        writeJsonString(out, e.type);
        out.write("\"}\n");
    }

    private static void writeJsonString(BufferedWriter out, String s) throws IOException {
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            switch (c) {
                case '"' -> out.write("\\\"");
                case '\\' -> out.write("\\\\");
                case '\b' -> out.write("\\b");
                case '\f' -> out.write("\\f");
                case '\n' -> out.write("\\n");
                case '\r' -> out.write("\\r");
                case '\t' -> out.write("\\t");
                default -> {
                    if (c < 0x20) {
                        out.write(String.format(Locale.ROOT, "\\u%04x", (int) c));
                    } else {
                        out.write(c);
                    }
                }
            }
        }
    }

    private static void deleteRecursively(Path root) {
        try (var stream = Files.walk(root)) {
            stream.sorted(Comparator.reverseOrder()).forEach(p -> {
                try { Files.deleteIfExists(p); } catch (IOException ignored) {}
            });
        } catch (IOException ignored) {}
    }
}
