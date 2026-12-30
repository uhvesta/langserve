import com.sun.source.util.JavacTask;
import java.io.*;
import java.net.URI;
import java.util.*;
import java.util.stream.Collectors;
import javax.lang.model.element.*;
import javax.lang.model.type.*;
import javax.lang.model.util.*;
import javax.tools.*;

/** What the compiler sees of the JDK with `--release N` (0: without), in the lines that `jdkapi` writes. Public API only. */
public class JdkApi {
    static Elements els;
    static Types types;
    static PrintStream out;
    static final Map<Modifier, Integer> BITS = Map.ofEntries(Map.entry(Modifier.PUBLIC, 1), Map.entry(Modifier.PRIVATE, 2), Map.entry(Modifier.PROTECTED, 4),
        Map.entry(Modifier.STATIC, 8), Map.entry(Modifier.FINAL, 16), Map.entry(Modifier.SYNCHRONIZED, 32), Map.entry(Modifier.VOLATILE, 64), Map.entry(Modifier.TRANSIENT, 128),
        Map.entry(Modifier.NATIVE, 256), Map.entry(Modifier.ABSTRACT, 1024), Map.entry(Modifier.STRICTFP, 2048));

    public static void main(String[] a) throws Exception {
        out = new PrintStream(new BufferedOutputStream(new FileOutputStream(FileDescriptor.out), 1 << 16), false, "UTF-8");
        JavaFileObject unit = new SimpleJavaFileObject(URI.create("mem:///X.java"), JavaFileObject.Kind.SOURCE) {
            @Override public CharSequence getCharContent(boolean i) { return "class X {}"; }
        };
        List<String> opts = a[0].equals("0") ? List.of("-proc:none") : List.of("--release", a[0], "-proc:none");
        JavacTask t = (JavacTask) ToolProvider.getSystemJavaCompiler().getTask(null, null, null, opts, null, List.of(unit));
        t.analyze();
        els = t.getElements();
        types = t.getTypes();
        Set<String> mods = new HashSet<>(Arrays.asList(a).subList(1, a.length));
        if (a[0].equals("8")) {
            // No modules: `module/package` of all that is there comes on standard input.
            for (String l : new BufferedReader(new InputStreamReader(System.in)).lines().sorted().toList()) {
                String[] w = l.split("/");
                if (mods.isEmpty() || mods.contains(w[0])) dump(els.getPackageElement(w[1]));
            }
        } else {
            for (ModuleElement m : els.getAllModuleElements()) {
                if (m.isUnnamed() || !mods.isEmpty() && !mods.contains(m.getQualifiedName().toString())) continue;
                for (ModuleElement.ExportsDirective e : ElementFilter.exportsIn(m.getDirectives())) if (e.getTargetModules() == null) dump(e.getPackage());
            }
        }
        out.flush();
    }

    static void dump(PackageElement p) { if (p != null) for (TypeElement k : ElementFilter.typesIn(p.getEnclosedElements())) dump(k); }

    static String bin(TypeMirror t) { return els.getBinaryName((TypeElement) ((DeclaredType) t).asElement()).toString().replace('.', '/'); }
    static String names(List<? extends TypeMirror> l) { return l.stream().map(e -> bin(types.erasure(e))).collect(Collectors.joining(",")); }

    static int flags(Element e) {
        int r = 0;
        for (Modifier m : e.getModifiers()) r |= BITS.getOrDefault(m, 0);
        if (e instanceof ExecutableElement x && x.isVarArgs()) r |= 0x80;
        if (els.isDeprecated(e)) r |= 0x10000;
        for (AnnotationMirror m : e.getAnnotationMirrors())
            if (((TypeElement) m.getAnnotationType().asElement()).getQualifiedName().contentEquals("java.lang.Deprecated"))
                for (var v : m.getElementValues().entrySet()) if (v.getKey().getSimpleName().contentEquals("forRemoval") && v.getValue().getValue().equals(true)) r |= 0x20000;
        return r;
    }

    static void dump(TypeElement k) {
        if ((flags(k) & 5) == 0) return;
        String n = els.getBinaryName(k).toString().replace('.', '/');
        List<TypeMirror> sup = new ArrayList<>();
        // An interface has none here, and `Object` in its class file.
        // `ERROR`: one that `ct.sym` lacks.
        if (k.getSuperclass() instanceof DeclaredType) sup.add(k.getSuperclass());
        else if (k.getKind().isInterface()) sup.add(els.getTypeElement("java.lang.Object").asType());
        sup.addAll(k.getInterfaces());
        String kind = k.getKind().isInterface() ? "interface" : k.getKind() == ElementKind.ENUM ? "enum" : "class";
        out.print("C " + n + " " + flags(k) + " " + kind + " " + names(sup));
        if (k.getKind() == ElementKind.RECORD) for (RecordComponentElement r : k.getRecordComponents()) out.print(" " + r.getSimpleName() + ":" + desc(r.asType()));
        out.println();
        for (Element m : k.getEnclosedElements()) {
            if (m instanceof TypeElement c) { dump(c); continue; }
            if ((flags(m) & 5) == 0 || m.getKind() == ElementKind.RECORD_COMPONENT) continue;
            if (m instanceof ExecutableElement x) {
                StringBuilder d = new StringBuilder("(");
                // The constructor of an inner class takes the instance around it.
                if (m.getKind() == ElementKind.CONSTRUCTOR && k.getNestingKind() == NestingKind.MEMBER && !k.getModifiers().contains(Modifier.STATIC)) d.append(desc(k.getEnclosingElement().asType()));
                for (VariableElement p : x.getParameters()) d.append(desc(p.asType()));
                out.println("M " + n + " " + x.getSimpleName() + " " + d + ")" + desc(x.getReturnType()) + " " + flags(x) + " " + names(x.getThrownTypes()));
            } else if (m instanceof VariableElement v) {
                Object c = v.getConstantValue();
                out.println("F " + n + " " + v.getSimpleName() + " " + desc(v.asType()) + " " + flags(v) + (c == null ? "" : " " + text(c)));
            }
        }
    }

    static String text(Object c) {
        if (c instanceof Float f) return "f" + Integer.toUnsignedString(Float.floatToRawIntBits(f));
        if (c instanceof Double d) return "d" + Long.toUnsignedString(Double.doubleToRawLongBits(d));
        if (c instanceof Boolean b) return b ? "1" : "0";
        if (c instanceof Character h) return "" + (int) h;
        if (c instanceof String s) {
            // `writeUTF` writes what a class file has.
            var o = new ByteArrayOutputStream();
            try { new DataOutputStream(o).writeUTF(s); } catch (IOException e) { throw new UncheckedIOException(e); }
            return "\"" + HexFormat.of().formatHex(o.toByteArray(), 2, o.size());
        }
        return c.toString();
    }

    static String desc(TypeMirror t) {
        t = types.erasure(t);
        return switch (t.getKind()) {
            case BYTE -> "B"; case CHAR -> "C"; case SHORT -> "S"; case INT -> "I"; case LONG -> "J";
            case FLOAT -> "F"; case DOUBLE -> "D"; case BOOLEAN -> "Z"; case VOID -> "V";
            case ARRAY -> "[" + desc(((ArrayType) t).getComponentType());
            default -> "L" + bin(t) + ";";
        };
    }
}
