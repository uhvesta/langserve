import java.util.function.Supplier;

// A local record is static, so a static method may make one, also a record of a method around it (JLS 8.10).
class Main {
    Object own;

    Runnable run(int n) {
        record Pair(int a, int b) {}
        class Inner {}
        return new Runnable() {
            Pair last;

            @Override
            public void run() { last = make(n); }

            private static Pair make(int n) { return new Pair(n, n); }

            private static Object bad() { return new Inner(); } // ERROR static-context
        };
    }

    static Object worse() { return own; } // ERROR static-context
}
