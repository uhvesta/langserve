import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.function.Function;

class Main {
    static CompletableFuture<?>[] toArray(List<CompletableFuture<?>> xs) {
        var futures = xs.stream().toArray(CompletableFuture<?>[]::new);
          //^ type: CompletableFuture<?>[]
                                //^ type: CompletableFuture<?>[]
        return futures;
    }

    static Object applyWild(Function<String, ?> f) {
        return f.apply("x");
    }
}
