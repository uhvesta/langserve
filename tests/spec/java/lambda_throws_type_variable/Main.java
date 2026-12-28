// 18.1.3, 18.5.2.2: a type variable of the `throws` of a lambda's function type is inferred from what the body throws
class Main {
    interface UnsafeFunction<T, R, E extends Throwable> { R apply(T t) throws E; }
    interface UnsafeConsumer<T, E extends Throwable> { void accept(T t) throws E; }

    static class Lock implements AutoCloseable { public void close() throws java.io.IOException { } }

    interface Service<T> {
        <R, E extends Throwable> R update(UnsafeFunction<T, R, E> f) throws E;
    }

    static void body(String s) throws Exception { }
    static String get(String s) throws Exception { return s; }

    static void f(Service<?> s) throws Exception {
        s.update(p -> {
            try (Lock l = new Lock()) { l.hashCode(); }
            return null;
        });
    }

    static <T, R, E1 extends Throwable, E2 extends Throwable> R apply(T t, UnsafeConsumer<T, E1> c, UnsafeFunction<T, R, E2> f) throws E1, E2 {
        c.accept(t);
        return f.apply(t);
    }

    static String g(String s) throws Exception { return apply(s, Main::body, r -> get(r)); }

    static String h(String s) {
        return apply(s, r -> { }, r -> get(r)); // ERROR unreported exception
    }
}
