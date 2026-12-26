// 15.13 ambiguity between static and unbound forms, varargs references, constructor inference
import java.util.*;
import java.util.function.*;

class Main {
    static class N {
        static String s(N n) { return "a"; }
        String s() { return "b"; }
        static String t(int... a) { return ""; }
    }

    static class Box<T> {
        T v;
        Box(T v) { this.v = v; }
    }

    interface Two { String go(int a, int b); }

    void f() {
        Function<N, String> bad = N::s; // ERROR both static s(N) and instance s() apply
        BiFunction<N, N, String> none = N::s; // ERROR nothing takes two
        Two t = N::t;
        Function<String, Box<String>> mk = Box::new;
        var b = mk.apply("x");
          //^ type: Box<String>
        Function<Integer, Box<String>> wrong = Box::new; // ERROR Integer is not a String
        Function<Integer, ArrayList<String>> cap = ArrayList::new;
        Supplier<List<int[]>> sl = ArrayList<int[]>::new;
        Function<Integer, List<String>[]> ga = List<String>[]::new; // ERROR generic array
        Consumer<String> discard = Box::new;
        Function<String, Integer> parse = Integer::parseInt;
        Function<Integer, String> str = Integer::toString; // ERROR ambiguous toString
        Function<Integer, String> valueOf = String::valueOf;
        String s = null;
        Supplier<Integer> npeLater = s::length;
        String mutable = "a";
        mutable = "b";
        Supplier<Integer> ok = mutable::length;
    }
}
