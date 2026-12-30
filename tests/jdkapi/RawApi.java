import java.io.*;
import java.lang.classfile.*;
import java.lang.classfile.attribute.*;
import java.lang.reflect.AccessFlag;
import java.net.URI;
import java.nio.file.*;
import java.util.*;
import java.util.stream.*;

/** What the class files of the classes named on standard input say that the compiler's API does not: synthetic methods, and
 * the marks of preview, restricted, value-based and signature polymorphic things. For JDK 24 or later. */
public class RawApi {
    static final Map<String, Integer> MARKS = Map.of("Ljdk/internal/PreviewFeature+Annotation;", 0x40000, "Ljdk/internal/javac/PreviewFeature;", 0x40000,
        "Ljdk/internal/javac/Restricted+Annotation;", 0x200000, "Ljdk/internal/javac/Restricted;", 0x200000, "Ljdk/internal/ValueBased+Annotation;", 0x400000, "Ljdk/internal/ValueBased;", 0x400000);

    static int marks(AttributedElement e) {
        int r = 0;
        List<Annotation> l = new ArrayList<>();
        e.findAttribute(Attributes.runtimeVisibleAnnotations()).ifPresent(a -> l.addAll(a.annotations()));
        e.findAttribute(Attributes.runtimeInvisibleAnnotations()).ifPresent(a -> l.addAll(a.annotations()));
        for (Annotation a : l) {
            int m = MARKS.getOrDefault(a.className().stringValue(), 0);
            r |= m;
            if (m == 0x40000) for (AnnotationElement v : a.elements()) if (v.name().equalsString("reflective") && v.value() instanceof AnnotationValue.OfBoolean b && b.booleanValue()) r |= 0x80000;
        }
        return r;
    }

    public static void main(String[] a) throws Exception {
        Set<String> want = new BufferedReader(new InputStreamReader(System.in)).lines().collect(Collectors.toCollection(LinkedHashSet::new));
        Map<String, Path> at = new HashMap<>();
        if (a[0].equals("0")) {
            Path r = FileSystems.getFileSystem(URI.create("jrt:/")).getPath("modules");
            try (Stream<Path> s = Files.walk(r)) { s.filter(p -> p.toString().endsWith(".class")).forEach(p -> { String n = p.subpath(2, p.getNameCount()).toString(); at.put(n.substring(0, n.length() - 6), p); }); }
        } else {
            String ch = Integer.toString(Integer.parseInt(a[0]), 36).toUpperCase();
            Path r = FileSystems.newFileSystem(Path.of(System.getProperty("java.home"), "lib", "ct.sym")).getPath("/");
            try (Stream<Path> s = Files.walk(r)) {
                s.filter(p -> p.toString().endsWith(".sig") && p.getName(0).toString().contains(ch)).forEach(p -> { String n = p.subpath(2, p.getNameCount()).toString(); at.put(n.substring(0, n.length() - 4), p); });
            }
        }
        for (String n : want) {
            ClassModel c = ClassFile.of().parse(Files.readAllBytes(at.get(n)));
            System.out.println("X " + n + " " + marks(c));
            for (FieldModel f : c.fields()) if (marks(f) != 0) System.out.println("X " + n + " " + f.fieldName() + " " + f.fieldType().stringValue() + " " + marks(f));
            for (MethodModel m : c.methods()) {
                int fl = m.flags().flagsMask();
                if ((fl & 5) == 0) continue;
                String who = n + " " + m.methodName() + " " + m.methodType().stringValue() + " ";
                if (m.flags().has(AccessFlag.SYNTHETIC)) {
                    int d = m.findAttribute(Attributes.deprecated()).isPresent() ? 0x10000 : 0;
                    String th = m.findAttribute(Attributes.exceptions()).map(e -> e.exceptions().stream().map(x -> x.asInternalName()).collect(Collectors.joining(","))).orElse("");
                    System.out.println("H " + who + (fl | d) + " " + th);
                    continue;
                }
                // JLS 15.12.3: native, one parameter of variable arity, `Object`.
                boolean poly = (n.equals("java/lang/invoke/MethodHandle") || n.equals("java/lang/invoke/VarHandle")) && (fl & 0x180) == 0x180 && m.methodType().stringValue().startsWith("([Ljava/lang/Object;)");
                int k = marks(m) | (poly ? 0x100000 : 0);
                if (k != 0) System.out.println("X " + who + k);
            }
        }
    }
}
