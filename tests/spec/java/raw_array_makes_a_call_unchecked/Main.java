import java.util.List;

interface Sel<T> { }

class Main {
    Sel<Number> all(int n, Sel<? extends Number>... s) { return null; }

    Sel<Number> arr(Sel<Integer>[] s) { return null; }

    // The result of a call that needs an unchecked conversion is erased (JLS 15.12.2.6).
    Sel<String> a(List<Sel<String>> l) { return all(1, l.toArray(new Sel[0])); }

    Sel<String> b(Sel[] s) { return arr(s); }

    Sel<String> c(Sel s) { return all(1, s, s); }

    Sel<String> no(Sel<Integer> s) { return all(1, s, s); } // ERROR type-mismatch
}
