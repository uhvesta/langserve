// 18.5.2: the element type of `asList` comes from the parameter it is passed to
import java.util.*;

class Main {
    static class U<A, B> {
        static <F, S> U<F, S> first(F f) { return null; }
        static <F, S> U<F, S> second(S s) { return null; }
    }
    Main(List<U<String, Integer>> xs) { }
    static Object f() {
        new Main(Arrays.asList(U.first(1), U.second(1))); // ERROR Integer is not a String
        return new Main(Arrays.asList(U.second(1), U.first("a")));
    }
}
