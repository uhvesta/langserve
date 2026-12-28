// 18.5.2: `U` of `thenCompose` is what the lambda yields, though the call goes to an Object
import java.util.concurrent.*;

class Main {
    static Object f(CompletableFuture<String> c, Object o) {
        return c.thenCompose(v -> (CompletableFuture<?>) o);
    }
    static Object g(CompletableFuture<String> c, Object o) {
        return c.thenCompose(v -> o); // ERROR Object is not a CompletionStage
    }
    static <T> T run(java.util.function.Supplier<T> s) { return s.get(); }
    static void h() {
        run(() -> { return null; }).hashCode();
      //^ type: Object
    }
}
