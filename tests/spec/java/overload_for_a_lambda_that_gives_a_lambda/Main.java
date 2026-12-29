import java.util.Map;

interface Sup<T> { T get() throws Exception; }

class Wrap<K, V> {
    Wrap<K, V> put(K k, Sup<V> v) { return this; }

    Wrap<K, V> put(K k, V v) { return this; }

    Wrap<K, V> put(Sup<K> k, V v) { return this; }
}

class Main {
    void m(Wrap<String, Sup<String>> w) {
        w.put("a", () -> {
            int n = 1;
            return () -> "b" + n;
        });
        w.put("a", () -> "b");
        w.put("a", () -> 1); // ERROR wrong-arguments
    }
}
