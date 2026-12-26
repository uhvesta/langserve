// 15.27.2 lambda bodies capture effectively final variables only, this means the enclosing this
import java.util.function.*;

class Main {
    int field;

    void f(int p) {
        Runnable r = () -> field++;
        Runnable s = () -> this.field = p;
        int[] box = {0};
        Runnable v = () -> box[0]++;
        int c;
        c = p;
        IntSupplier w = () -> c;
        Supplier<Main> x = () -> this;
        IntBinaryOperator y = (m, n) -> { m = n; return m; };
    }

    static void g() {
        Runnable r = () -> this.toString(); // ERROR no this in static context
    }
}
