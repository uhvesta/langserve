// 8.4.8.3, 4.6: what a type parameter erases to is not known when its bound is not
import java.util.Comparator;

class Main<K, V> {
    static <K extends Comparable<? super K>, V> void of(K k, V v) { }
    static <K, V> void of(K k, V v) { }

    static <E extends Comparable<? super E>> void copyOf(E[] a) { }
    static <Z> void copyOf(Z[] a) { }

    static <A> void same(A a) { }
    static <B> void same(B b) { } // ERROR both erase to Object

    static void list(Main<String, String> m) { }
    static void list(Main<Integer, String> m) { } // ERROR both erase to Main
}
