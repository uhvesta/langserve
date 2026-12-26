// 15.27.2 lambda bodies capture effectively final variables only, this means the enclosing this
import java.util.function.*;

class Main {
    int field;

    void f(int p) {
        int a = 0;
        Runnable r = () -> field++;
        Runnable s = () -> this.field = p;
        Runnable t = () -> a++; // ERROR cannot assign a captured local
        int b = 1;
        Runnable u = () -> System.out.println(b); // ERROR b changes later
        b = 2;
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
