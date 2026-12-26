// 9.9 function types of wildcard-parameterized functional interfaces
import java.util.function.*;

class Main {
    void f() {
        Function<? super String, ? extends Number> a = s -> s.length();
        Consumer<? super Integer> b = n -> n.intValue();
        Supplier<? extends CharSequence> c = () -> "x";
        Predicate<?> d = o -> o.hashCode() > 0;
        Number r = a.apply("x");
        Integer bad = a.apply("x"); // ERROR only a Number
        a.apply(1); // ERROR needs a String
        Comparable<? extends Number> e = x -> 0;
        Function<?, String> g = o -> o.toString();
        g.apply("x"); // ERROR capture parameter
        BiFunction<Integer, ? super Integer, Integer> h = (x, y) -> x + y;
        UnaryOperator<String> i = String::trim;
        Function<String, Object> j = i::apply;
        UnaryOperator<String> k = j::apply; // ERROR Object is not String
    }
}
