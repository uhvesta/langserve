// 14.20.3 an existing variable used as a resource must be effectively final
class Main {
    static class Quiet implements AutoCloseable {
        public void close() {}
    }

    Quiet field = new Quiet();

    void f(Quiet p) {
        try (field) {} // ERROR a mutable field is not effectively final
        try (this.field) {} // ERROR a mutable field is not effectively final
        Quiet r = new Quiet();
        r = new Quiet();
        try (r) {} // ERROR not effectively final
        try (p) {} // ERROR parameter is assigned below
        p = null;
    }
}
