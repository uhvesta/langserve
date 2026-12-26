// 15.25 ternary primitive/reference LUB and anonymous class swapped type variable clash
package p;

abstract class Loader<K, V> {
    public abstract V load(K key);
    public V reload(V oldValue, K key) {
        return oldValue;
    }
}

class Main {
    void ternary(boolean cond) {
        double d = cond ? 1 : 2.5;
        long l = cond ? 1 : 2L;
        int bad = 10 - (cond ? 1 : "no"); // ERROR bad operand types for '-'
        int sum = (int) d + (int) l;
          //^ type: int
    }

    static <K, V> Loader<K, V> wrap(Loader<K, V> inner) {
        return new Loader<K, V>() {
            @Override
            public V load(K key) {
                return inner.load(key);
            }

            @Override // ERROR does not override reload(V, K)
            public V reload(K key, V oldValue) { // ERROR same erasure as reload(V, K)
                return oldValue;
            }
        };
    }
}
