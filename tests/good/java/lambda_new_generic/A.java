import java.util.*;
import java.util.function.*;
class A {
    static class Session {}
    static class PMap<K, V> extends HashMap<K, V> { PMap(Session s, Comparator<K> c) {} }
    static <M, N> M h(Function<Session, M> f, Supplier<N> n) { return null; }
    static <K extends Comparable<? super K>, V> PMap<K, V> g() {
        return h(session -> new PMap<K, V>(session, Comparator.naturalOrder()), TreeMap::new);
    }
}
