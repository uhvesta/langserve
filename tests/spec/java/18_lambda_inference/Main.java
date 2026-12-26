// 18.2 and 18.5 implicit lambda parameter types flow from other arguments and earlier calls
import java.util.*;
import java.util.function.*;
import java.util.stream.*;

class Main {
    record P(String name, int age) {}

    static <A, B, C> C chain(A a, Function<A, B> f, Function<B, C> g) { return g.apply(f.apply(a)); }

    void f(List<P> ps) {
        var a = chain("abc", s -> s.length(), n -> n * 2.0);
          //^ type: Double
        var names = ps.stream().map(p -> p.name()).collect(Collectors.toList());
          //^ type: List<String>
        var byAge = ps.stream().collect(Collectors.groupingBy(P::age, Collectors.mapping(P::name, Collectors.toSet())));
          //^ type: Map<Integer,Set<String>>
        var lens = Stream.of("a", "bb").mapToInt(String::length).boxed().toList();
          //^ type: List<Integer>
        var total = ps.stream().reduce(0, (acc, p) -> acc + p.age(), Integer::sum);
          //^ type: Integer
        ps.sort(Comparator.comparing(P::name).thenComparingInt(P::age));
        ps.sort(Comparator.comparing(p -> p.name()));
        ps.sort(Comparator.comparing(p -> p.name()).reversed()); // ERROR receiver of reversed gives no target
        ps.sort(Comparator.comparing((P p) -> p.name()).reversed());
        Map<String, List<P>> m = new HashMap<>();
        m.computeIfAbsent("k", k -> new ArrayList<>()).add(ps.get(0));
        m.merge("k", new ArrayList<>(), (x, y) -> { x.addAll(y); return x; });
        Stream.of(1, 2).map(n -> n.length()); // ERROR Integer has no length
        List<String> wrong = ps.stream().map(P::age).toList(); // ERROR Integer elements
    }
}
