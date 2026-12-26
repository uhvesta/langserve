// 15.13 the four kinds of method reference and their typing
import java.util.*;
import java.util.function.*;

class Main {
    int base;

    static int twice(int x) { return 2 * x; }
    int plus(int x) { return base + x; }
    String show() { return "" + base; }

    void f(Main m) {
        IntUnaryOperator a = Main::twice;
        IntUnaryOperator b = m::plus;
        IntUnaryOperator c = this::plus;
        Function<Main, String> d = Main::show;
        BiFunction<Main, Integer, Integer> e = Main::plus;
        Supplier<Main> g = Main::new;
        Function<Integer, int[]> h = int[]::new;
        Function<String, Integer> i = String::length;
        Function<String, Integer> j = "abc"::indexOf;
        Comparator<String> k = String::compareToIgnoreCase;
        Supplier<String> l = super::toString;
        Runnable n = m::show;
        ToIntFunction<List<?>> o = List::size;
        IntUnaryOperator bad1 = Main::plus; // ERROR needs a receiver
        Function<Main, String> bad2 = m::show; // ERROR arity
        Function<String, String> bad3 = String::missing; // ERROR no such method
        IntFunction<String> bad4 = Main::twice; // ERROR int is not a String
        Supplier<Integer> bad5 = Main::twice; // ERROR arity
        var bad6 = m::show; // ERROR no target for var
        Object bad7 = Main::new; // ERROR Object is not functional
    }
}
