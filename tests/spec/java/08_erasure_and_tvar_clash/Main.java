// 8.4.8 swapped type variable erasure clash, fixed TV arg mismatch, TV arithmetic, TV return bound
import java.util.*;

interface Conn<N, V> {
    void add(N node, V value);
}

class BadConn<N, V> implements Conn<N, V> { // ERROR does not override abstract method add
    @Override // ERROR does not override
    public void add(V value, N node) {} // ERROR name clash same erasure
}

class Peeker<E> {
    String peek() { return ""; }
}

class BadPeeker<T> extends Peeker<T> {
    public T peek() { return null; } // ERROR incompatible return type
}

class Use<K, V> {
    void f(Map<K, V> m, K k, V v) {
        m.put(k, v);
        m.put(v, k); // ERROR V cannot be converted to K
        int x = 1 + k; // ERROR bad operand types for +
        String s = "a" + k;
    }
}
