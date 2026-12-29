import java.util.concurrent.Callable;

class Main {
    private final Cur<String> e = new Cur<>(() -> {
        class F extends Mod<String> { String s() { String n = "a"; return n; } }
        return new F();
    });

    void m() {
        // The `return` of a class in the lambda is not the lambda's.
        String s = of(() -> { class F { int a() { return 1; } } return "a"; });
        int z = of(() -> { class F { int a() { return 1; } } return "a"; }); // ERROR type-mismatch
    }

    static <T> T of(Callable<T> c) { return null; }
}

abstract class Mod<T> { }

class Cur<T> { Cur(Callable<Mod<T>> c) { } }
