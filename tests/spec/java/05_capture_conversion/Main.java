// 5.1.10 capture conversion: helper methods unlock a wildcard, two captures never match
import java.util.*;

class Main {
    static <T> void swap(List<T> l) { l.set(0, l.get(1)); }
    static <T> void two(List<T> a, List<T> b) {}
    static <T> void add(List<T> a, T t) {}

    static class Node<T extends Comparable<T>> {
        T value;
        T get() { return value; }
        void set(T t) {}
    }

    void f(List<?> l, List<? extends Number> n, Node<?> node, Map<?, ?> m) {
        swap(l);
        two(l, l); // ERROR two captures of one variable
        add(l, l.get(0)); // ERROR each capture is fresh
        l.set(0, l.get(0)); // ERROR capture
        l.add(null);
        Object o = l.get(0);
        Comparable<?> c = node.get();
        node.set(node.get()); // ERROR separate captures
        Number x = n.get(0);
        for (Map.Entry<?, ?> e : m.entrySet()) {
            Object k = e.getKey();
        }
        m.get("anything");
        m.put("k", "v"); // ERROR capture
        List<? super Integer> s = new ArrayList<Number>();
        s.add(1);
        s.add(2.0); // ERROR Double into super Integer
        Object got = s.get(0);
        var v = n.get(0);
        v.intValue();
    }
}
