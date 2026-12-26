// 18.5.2 inference through nested generic invocations, poly expressions in conditionals
import java.util.*;
import java.util.function.*;

class Main {
    static <T> List<T> wrap(T t) { return List.of(t); }
    static <T> List<T> join(List<? extends T> a, List<? extends T> b) { return null; }
    static <T> T pick(Supplier<T> s) { return s.get(); }
    static <R> R apply(Function<? super String, ? extends R> f) { return f.apply(""); }
    static <T extends Comparable<? super T>> void sort(List<T> l) {}

    void f(boolean b) {
        List<List<Number>> a = wrap(wrap(1));
        var c = join(wrap(1), wrap(2.0));
        Number n = c.get(0);
        List<String> d = pick(() -> pick(ArrayList::new));
        var e = apply(s -> apply(t -> s.length() + t.length()));
          //^ type: Integer
        List<Object> g = b ? wrap("s") : wrap(1);
        List<String> h = b ? wrap("s") : wrap(1); // ERROR Integer arm
        Set<String> i = pick(() -> new TreeSet<>());
        List<String> j = apply(s -> wrap(s));
        List<Integer> k = apply(s -> wrap(s)); // ERROR String list
        sort(wrap("a"));
        sort(wrap(new Object())); // ERROR not comparable
        Map<String, Map<Integer, List<Long>>> deep = new HashMap<>();
        deep.computeIfAbsent("a", x -> new HashMap<>()).computeIfAbsent(1, x -> new ArrayList<>()).add(2L);
        deep.computeIfAbsent("a", x -> new HashMap<>()).computeIfAbsent("b", x -> null); // ERROR String key where Integer
    }
}
