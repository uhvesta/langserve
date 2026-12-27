// 8.1.3, 8.5, 15.9, 18.5: generic outer/inner prefixes, contravariant diamond, array element diamond, bounded static calls
package p;

import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.concurrent.ConcurrentHashMap;

class Main {
    static class Outer<T> {
        class Inner {
            Inner() {}
        }

        class GenInner<U> {
            final U value;
            GenInner(U value) { this.value = value; }
        }

        Inner field = new Inner();

        Inner makeInner() {
            var x = new Inner();
              //^ type: Outer<T>.Inner
            var f = field;
              //^ type: Outer<T>.Inner
            return f != null ? f : x;
        }

        GenInner<?> makeGenInner() {
            GenInner<?> g = new GenInner<>("ok");
            var gv = g;
              //^ type: Outer<T>.GenInner<?>
            return gv;
        }

        static boolean isRawInner(Object o) {
            return o instanceof Outer.Inner;
        }
    }

    static <C, K extends C, V> TreeMap<K, V> contravariantDiamond(Comparator<C> cmp) {
        TreeMap<K, V> m = new TreeMap<>(cmp);
        var mv = m;
          //^ type: TreeMap<K, V>
        return mv;
    }

    @SuppressWarnings("unchecked")
    static Map<String, Integer> arrayElementDiamond() {
        Map<String, Integer>[] arr = new Map[1];
        arr[0] = new ConcurrentHashMap<>(3);
        var elem = arr[0];
          //^ type: Map<String, Integer>
        return elem;
    }

    static class Box<C extends Comparable<?>> {}

    static <C extends Comparable<?>> Box<C> box() {
        return new Box<>();
    }

    static List<Box<?>> boundedStaticCall() {
        List<Box<?>> xs = List.of(box());
        var out = xs;
          //^ type: List<Box<?>>
        return out;
    }
}
