import java.util.function.BiFunction;
import java.util.function.Function;
import java.util.function.UnaryOperator;

// A type parameter that a lambda's result decides is not its bound (JLS 18.5.2.2).
class Main {
    static class Core extends RuntimeException {
        Core(String m) {}

        static Core from(String m, Throwable c, boolean b) { return null; }
    }

    static <T extends Throwable> T log(Function<String, T> f) { return null; }

    static <T extends Throwable> T log(Throwable c, BiFunction<String, Throwable, T> f) { return null; }

    static <T extends Number> T num(Function<String, T> f) { return null; }

    static <T extends Number> T same(UnaryOperator<T> f) { return null; }

    void ok(Object r) {
        try {
            r.wait();
        } catch (InterruptedException e) {
            throw log(e, (msg, cause) -> Core.from(msg, cause, false));
        }
        throw log(m -> new Core(m));
    }

    void types() {
        var a = num(m -> 1);
          //^ type: Integer
        var b = same(x -> x);
          //^ type: Number
        var c = log(m -> { return new Core(m); });
          //^ type: Core
        Integer i = num(m -> 1);
    }

    void no() {
        throw log(m -> new Exception(m)); // ERROR
    }
}
