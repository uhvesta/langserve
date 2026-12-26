import com.sun.source.tree.*;
import com.sun.source.util.*;
import com.sun.tools.javac.api.*;
import com.sun.tools.javac.code.*;
import com.sun.tools.javac.tree.*;
import com.sun.tools.javac.tree.JCTree.*;
import com.sun.tools.javac.util.*;
import com.sun.tools.javac.tree.TreeInfo;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.List;
import javax.tools.*;

/** Oracle OUT ARGFILE: javac options and files, one a line. Dumps what attribution found. */
public class Oracle {
  static Types types; static Symtab syms; static JavacTrees trees;
  static final Map<JavaFileObject, int[]> maps = new HashMap<>();
  static final Map<JavaFileObject, String> texts = new HashMap<>();
  static String text(JavaFileObject f) { return texts.computeIfAbsent(f, k -> { try { return k.getCharContent(true).toString(); } catch (IOException e) { return ""; } }); }
  /** Bytes before each char, or an empty array for ASCII. */
  static int at(JavaFileObject f, int pos) {
    int[] m = maps.computeIfAbsent(f, k -> {
      String s = text(k); boolean plain = true;
      for (int i = 0; i < s.length(); i++) if (s.charAt(i) > 127) { plain = false; break; }
      if (plain) return new int[0];
      int[] r = new int[s.length() + 1]; int n = 0;
      for (int i = 0; i < s.length(); i++) { r[i] = n; char c = s.charAt(i); n += c < 128 ? 1 : c < 2048 ? 2 : Character.isSurrogate(c) ? 2 : 3; }
      r[s.length()] = n; return r; });
    return m.length == 0 || pos < 0 ? pos : m[Math.min(pos, m.length - 1)];
  }
  static int nameFrom(String s, int from, String name) {
    int i = Math.max(from, 0);
    while ((i = s.indexOf(name, i)) >= 0) {
      boolean l = i == 0 || !Character.isJavaIdentifierPart(s.charAt(i - 1));
      int e = i + name.length();
      if (l && (e >= s.length() || !Character.isJavaIdentifierPart(s.charAt(e)))) return i;
      i = e;
    }
    return from;
  }
  static Map<Symbol, String> where = new HashMap<>();
  static String loc(Symbol s) {
    if (s == null) return "-\t0";
    if (s instanceof Symbol.VarSymbol v && v.owner != null && v.name.toString().equals("length") && v.owner == syms.arrayClass) return "array\t0";
    if (s instanceof Symbol.PackageSymbol) return "package\t0";
    String w = where.get(s.baseSymbol());
    if (w != null) return w;
    Symbol.ClassSymbol c = s.enclClass();
    if (s.isConstructor() && c != null && where.get(c) != null) return where.get(c);
    if (c == null) return "none\t0";
    if (s.owner instanceof Symbol.ClassSymbol && where.get(c) != null) return where.get(c);
    Symbol o = c; while (o.owner != null && o.owner.kind != Kinds.Kind.PCK && o.owner.kind != Kinds.Kind.NIL) o = o.owner; return "class:" + (o.owner == null ? "" : o.flatName()) + "\t0";
  }
  static String show(Type t) {
    if (t == null) return "?";
    if (t instanceof Type.MethodType || t instanceof Type.ForAll) return "(" + shows(t.getParameterTypes()) + ")" + show(t.getReturnType());
    return t.toString().replace('\t', ' ').replace('\n', ' ');
  }
  static String shows(Iterable<Type> ts) { StringBuilder b = new StringBuilder(); for (Type t : ts) { if (b.length() > 0) b.append(","); b.append(show(t)); } return b.toString(); }
  static String erased(Type t) { try { return t == null ? "?" : show(types.erasure(t)); } catch (Throwable e) { return "?"; } }

  public static void main(String[] a) throws Exception {
    PrintStream out = new PrintStream(new BufferedOutputStream(new FileOutputStream(a[0]), 1 << 16), false, "UTF-8");
    List<String> opts = new ArrayList<>(), files = new ArrayList<>();
    for (String l : Files.readAllLines(Path.of(a[1]))) { if (l.endsWith(".java")) files.add(l); else if (!l.isEmpty()) opts.add(l); }
    JavacTool tool = JavacTool.create();
    DiagnosticCollector<JavaFileObject> ds = new DiagnosticCollector<>();
    StandardJavaFileManager fm = tool.getStandardFileManager(ds, null, StandardCharsets.UTF_8);
    BasicJavacTask task = (BasicJavacTask) tool.getTask(null, fm, ds, opts, null, fm.getJavaFileObjectsFromStrings(files));
    List<CompilationUnitTree> units = new ArrayList<>();
    for (CompilationUnitTree u : task.parse()) units.add(u);
    task.analyze();
    Context cx = task.getContext();
    types = Types.instance(cx); syms = Symtab.instance(cx); trees = JavacTrees.instance(cx);
    for (CompilationUnitTree u : units) decls((JCCompilationUnit) u);
    for (CompilationUnitTree u : units) dump((JCCompilationUnit) u, out);
    for (Diagnostic<? extends JavaFileObject> d : ds.getDiagnostics())
      if (d.getKind() == Diagnostic.Kind.ERROR && d.getSource() != null)
        out.println("E\t" + d.getSource().getName() + "\t" + d.getLineNumber() + "\t" + at(d.getSource(), (int) d.getPosition()) + "\t" + d.getCode() + "\t" + d.getMessage(Locale.ROOT).replace('\n', ' ').replace('\t', ' '));
    out.close();
  }

  static void decls(JCCompilationUnit u) {
    JavaFileObject f = u.sourcefile; String s = text(f), p = f.getName();
    new com.sun.tools.javac.tree.TreeScanner() {
      void put(Symbol y, int pos, String n) { if (y != null) where.putIfAbsent(y, p + "\t" + at(f, nameFrom(s, pos, n))); }
      public void visitClassDef(JCClassDecl t) { if (t.name.length() > 0) put(t.sym, t.pos, t.name.toString()); else put(t.sym, t.pos, "{"); super.visitClassDef(t); }
      public void visitMethodDef(JCMethodDecl t) {
        boolean ctor = t.name.toString().equals("<init>");
        // What the compiler added stands where its class does.
        if ((t.mods.flags & (Flags.GENERATEDCONSTR | Flags.GENERATED_MEMBER)) == 0) put(t.sym, t.pos, ctor ? t.sym != null ? t.sym.owner.name.toString() : "" : t.name.toString());
        super.visitMethodDef(t);
      }
      public void visitVarDef(JCVariableDecl t) { if (t.name != null && t.name.length() > 0) put(t.sym, t.pos, t.name.toString()); super.visitVarDef(t); }
      public void visitTypeParameter(JCTypeParameter t) { if (t.type != null) put(t.type.tsym, t.pos, t.name.toString()); super.visitTypeParameter(t); }
    }.scan(u);
  }

  /** kind, at, declaration, name, type, erased type. */
  static void dump(JCCompilationUnit u, PrintStream out) {
    JavaFileObject f = u.sourcefile; String s = text(f);
    out.println("U\t" + f.getName());
    new com.sun.tools.javac.tree.TreeScanner() {
      void use(String k, int pos, Symbol y, String name, Type t) {
        if (pos < 0 || name.isEmpty() || !s.startsWith(name, pos)) return;
        String kind = y == null ? "?" : y.kind.toString();
        out.println(k + "\t" + at(f, pos) + "\t" + kind + "\t" + loc(y) + "\t" + name + "\t" + show(t) + "\t" + erased(t));
      }
      public void visitIdent(JCIdent t) { use("I", t.pos, t.sym, t.name.toString(), t.type); }
      public void visitSelect(JCFieldAccess t) {
        scan(t.selected);
        // `pos` is the dot.
        if (t.pos < 0 || t.pos >= s.length() || s.charAt(t.pos) != '.') return;
        use("S", nameFrom(s, t.pos + 1, t.name.toString()), t.sym, t.name.toString(), t.type);
      }
      public void visitReference(JCMemberReference t) { super.visitReference(t); String n = t.name.toString(); if (!n.equals("<init>")) use("R", nameFrom(s, TreeInfo.endPos(t.expr) > 0 ? t.expr.getEndPosition(u.endPositions) : t.pos, n), t.sym, n, t.referentType); }
      public void visitApply(JCMethodInvocation t) {
        super.visitApply(t);
        out.println("A\t" + at(f, t.getStartPosition()) + "\t" + at(f, t.getEndPosition(u.endPositions)) + "\t" + show(t.type) + "\t" + erased(t.type));
      }
      public void visitNewClass(JCNewClass t) {
        super.visitNewClass(t);
        JCTree c = t.clazz; while (true) { if (c instanceof JCTypeApply x) c = x.clazz; else if (c instanceof JCAnnotatedType x) c = x.underlyingType; else break; }
        int p = c instanceof JCFieldAccess x ? nameFrom(s, x.pos + 1, x.name.toString()) : c.pos;
        out.println("N\t" + at(f, p) + "\t" + loc(t.constructor) + "\t" + show(t.type) + "\t" + erased(t.type));
      }
      public void visitMethodDef(JCMethodDecl t) {
        if ((t.mods.flags & (Flags.GENERATEDCONSTR | Flags.GENERATED_MEMBER)) == 0) {
          Thrown w = new Thrown(); 
          if (t.body != null) w.scan(t.body);
          StringBuilder d = new StringBuilder(), b = new StringBuilder();
          for (JCExpression e : t.thrown) d.append(d.length() > 0 ? "," : "").append(erased(e.type));
          TreeSet<String> all = new TreeSet<>(); for (Type x : w.now) all.add((checked(x) ? "" : "~") + erased(x));
          for (String x : all) b.append(b.length() > 0 ? "," : "").append(x);
          out.println("T\t" + at(f, t.pos) + "\t" + t.name + "\t" + d + "\t" + b);
        }
        super.visitMethodDef(t);
      }
    }.scan(u);
  }
  static boolean checked(Type t) {
    if (t.hasTag(TypeTag.TYPEVAR)) return checked(types.supertype(t));
    return !(types.isSubtype(t, syms.errorType) || types.isSubtype(t, syms.runtimeExceptionType) || t.hasTag(TypeTag.BOT) || t.isErroneous());
  }

  /** What leaves a body, as Flow computes it, unchecked `throw`s and declared ones included. */
  static class Thrown extends com.sun.tools.javac.tree.TreeScanner {
    List<Type> now = new ArrayList<>();
    Map<Symbol, List<Type>> rethrow = new HashMap<>();
    void add(Type t) { if (t == null || t.hasTag(TypeTag.BOT)) return; for (Type o : now) if (types.isSameType(o, t)) return; now.add(t); }
    void adds(Iterable<Type> ts) { for (Type t : ts) add(t); }
    public void visitLambda(JCLambda t) { }
    public void visitClassDef(JCClassDecl t) { }
    public void visitApply(JCMethodInvocation t) { super.visitApply(t); if (t.meth.type != null) adds(t.meth.type.getThrownTypes()); }
    public void visitNewClass(JCNewClass t) { super.visitNewClass(t); if (t.constructorType != null) adds(t.constructorType.getThrownTypes()); }
    public void visitThrow(JCThrow t) {
      super.visitThrow(t);
      Symbol y = TreeInfo.symbol(t.expr);
      if (y != null && rethrow.containsKey(y) && (y.flags() & (Flags.FINAL | Flags.EFFECTIVELY_FINAL)) != 0) adds(rethrow.get(y)); else add(t.expr.type);
    }
    public void visitTry(JCTry t) {
      List<Type> outer = now; now = new ArrayList<>();
      for (JCTree r : t.resources) {
        scan(r);
        Type rt = r instanceof JCVariableDecl v ? v.sym.type : r.type;
        for (Symbol m : types.membersClosure(rt.hasTag(TypeTag.TYPEVAR) ? rt.getUpperBound() : rt, false).getSymbolsByName(names("close", r)))
          if (m instanceof Symbol.MethodSymbol x && x.params().isEmpty()) { adds(types.memberType(rt, m).getThrownTypes()); break; }
      }
      scan(t.body);
      List<Type> body = now, left = new ArrayList<>(body); now = outer;
      List<Type> after = new ArrayList<>();
      for (JCCatch c : t.catchers) {
        List<Type> cs = new ArrayList<>();
        if (c.param.vartype instanceof JCTypeUnion un) for (JCExpression e : un.alternatives) cs.add(e.type); else cs.add(c.param.sym.type);
        List<Type> got = new ArrayList<>();
        for (Type ct : cs) for (Type b : left) if (types.isSubtype(b, ct)) got.add(b); else if (types.isSubtype(ct, b) && !types.isSameType(ct, b)) got.add(ct);
        for (Type ct : cs) left.removeIf(b -> types.isSubtype(b, ct));
        rethrow.put(c.param.sym, got);
        List<Type> keep = now; now = after; scan(c.body); now = keep;
      }
      List<Type> fin = new ArrayList<>(); boolean ends = false;
      if (t.finalizer != null) { List<Type> keep = now; now = fin; scan(t.finalizer); now = keep; ends = !t.finallyCanCompleteNormally; }
      if (!ends) { adds(left); adds(after); }
      adds(fin);
    }
    Name names(String s, JCTree r) { return r instanceof JCVariableDecl v ? v.name.table.fromString(s) : syms.objectType.tsym.name.table.fromString(s); }
  }
}
