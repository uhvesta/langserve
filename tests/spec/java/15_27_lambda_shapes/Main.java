// 15.27 lambda parameters and bodies against the function type
import java.util.function.*;

class Main {
    void f() {
        BiFunction<Integer, Integer, Integer> a = (x, y) -> x + y;
        BiFunction<Integer, Integer, Integer> b = (var x, var y) -> x - y;
        BiFunction<Integer, Integer, Integer> c = (Integer x, Integer y) -> x * y;
        BiFunction<Integer, Integer, Integer> d = (int x, int y) -> 0; // ERROR declared int not Integer
        BiFunction<Integer, Integer, Integer> e = (var x, y) -> 0; // ERROR mixed var and implicit
        Function<String, Integer> g = x -> { if (x == null) return 0; return x.length(); };
        Function<String, Integer> h = x -> { if (x == null) return 0; }; // ERROR may complete without value
        Function<String, Integer> i = x -> { if (x == null) return; return 1; }; // ERROR mixed returns
        Consumer<String> j = x -> x.length();
        Consumer<String> k = x -> x.length() + 1; // ERROR not a statement expression
        Runnable l = () -> 1; // ERROR value in void lambda
        Supplier<String> m = () -> {}; // ERROR no value
        Supplier<String> n = () -> { throw new RuntimeException(); };
        Function<String, String> o = x -> x.missing(); // ERROR unknown method
        Function<Integer, Integer> p = (x) -> x + 1;
        Function<Integer> q = x -> x; // ERROR wrong number of type arguments
        Supplier<Supplier<Integer>> r = () -> () -> 1;
        Function<Integer, Function<Integer, Integer>> s = x -> y -> x + y;
        BinaryOperator<Integer> t = x -> x; // ERROR wrong arity
    }
}
