import java.util.*;
class A {
    static class P implements Comparable<P> { public int compareTo(P p) { return 0; } }
    @SafeVarargs static <T> List<T> list(T... ts) { return Arrays.asList(ts); }
    static void f(P actual) { List<Comparable<? extends Comparable<?>>> l = list(actual, "some"); }
}
