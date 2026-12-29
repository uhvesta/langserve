import java.util.List;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.Function;
import java.util.function.Supplier;

// `return` in the body of a lambda gives what the lambda has to give, not what the method around it has to.
class Main {
    interface Retriever<K, P> {
        List<P> get(K k, Integer n);
    }

    List<Long> page(String t, Integer n, AtomicReference<String> tag) { return null; }

    Supplier<Retriever<String, Long>> provider(Object context) {
        return () -> {
            AtomicReference<String> tag = new AtomicReference<>();
            if (context == null) { return (token, size) -> page(token, size, tag); }
            return (token, size) -> page(token, size, tag);
        };
    }

    Supplier<Function<String, Integer>> chosen(int k) {
        switch (k) {
            case 1 -> { return () -> s -> s.length(); }
            default -> { return () -> { return s -> s.length(); }; }
        }
    }

    Supplier<Function<String, Integer>> no() {
        return () -> {
            return (a, b) -> 1; // ERROR
        };
    }
}
