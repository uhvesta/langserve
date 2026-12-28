// 18.5.1: a collector nested two deep: groupingBy(.., mapping(.., toSet()))
import java.util.*;
import java.util.function.*;
import java.util.stream.*;

class Main {
    record P(String name, int age) {}

    static <X, T, D, A> Map<X, D> down(Function<? super T, X> f, Collector<? super T, A, D> d) { return null; }

    static void f(List<P> ps) {
        var byAge = Collectors.groupingBy(P::age, Collectors.mapping(P::name, Collectors.toSet()));
          //^ type: Collector<P, ?, Map<Integer, Set<String>>>
        var counts = ps.stream().collect(Collectors.groupingBy(P::name, Collectors.counting()));
          //^ type: Map<String, Long>
        var sorted = down(P::age, Collectors.mapping(P::name, Collectors.toList()));
          //^ type: Map<Integer, List<String>>
    }
}
