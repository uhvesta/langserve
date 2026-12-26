// 15.12.2.1 and 15.12.2.5 overloads taking functional interfaces
import java.util.function.*;
import java.util.concurrent.Callable;

class Main {
    static int run(Runnable r) { return 0; }
    static String run(Callable<String> c) { return ""; }

    static int sup(Supplier<Integer> s) { return 0; }
    static String sup(Function<String, Integer> f) { return ""; }

    static void cons(Consumer<String> c) {}
    static void cons(Function<String, String> f) {}

    static void len(Consumer<String> c) {}
    static void len(Function<String, Integer> f) {}

    static void same(Predicate<String> p) {}
    static void same(Function<String, Boolean> f) {}

    static int num(IntSupplier s) { return 0; }
    static String num(Supplier<Object> s) { return ""; }

    void f() {
        var a = run(() -> {});
          //^ type: int
        var b = run(() -> "s");
          //^ type: String
        var c = sup(() -> 1);
          //^ type: int
        var d = sup(x -> 1);
          //^ type: String
        cons(x -> {});
        cons(x -> "v");
        len((String x) -> x.length());
        len(x -> x.length()); // ERROR implicit lambda is ambiguous between void and value
        len(x -> {});
        same(x -> true); // ERROR implicit lambda cannot choose
        same(String::isEmpty);
        var e = num(() -> 1);
          //^ type: int
        run(() -> 1); // ERROR int result fits neither
    }
}
