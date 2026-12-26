// 18.2 wildcard inference into generic bounds and diamond in qualified field assignment
import java.util.*;

class Main<K, V> {
    interface Pred<T> {}
    interface Entry<K, V> {}
    interface Future<V> {}
    interface Combiner<V> {}
    interface Ref<K, V, E> {}
    static final class RefImpl<K, V, E> implements Ref<K, V, E> {
        RefImpl(V value, E entry) {}
    }

    static <T> Pred<T> in(Collection<? extends T> target) { return null; }
    static <T> Pred<T> not(Pred<T> p) { return p; }
    static <V> Combiner<V> whenAll(Iterable<? extends Future<? extends V>> futures) { return null; }

    boolean removeEntriesIf(Pred<? super Entry<K, Collection<V>>> p) { return false; }

    boolean removeAll(Collection<?> c) {
        return removeEntriesIf(in(c)) && removeEntriesIf(not(in(c)));
    }

    Combiner<Object> combine(List<Future<?>> inputs) {
        var c = whenAll(inputs);
        return c;
    }

    void badCombine(List<Future<?>> inputs) {
        Combiner<String> bad = whenAll(inputs); // ERROR wildcard does not fit String
    }

    static class Node<K, V> {
        Ref<K, V, Node<K, V>> ref;
    }

    static class Helper<K, V> {
        void set(Node<K, V> entry, V value) {
            Ref<K, V, Node<K, V>> r = new RefImpl<>(value, entry);
            entry.ref = new RefImpl<>(value, entry);
            var ok = r;
              //^ type: Ref<K, V, Node<K, V>>
        }
    }
}
