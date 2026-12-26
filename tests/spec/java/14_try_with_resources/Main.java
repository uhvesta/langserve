// 14.20.3 resources: AutoCloseable types, implicit finality and existing variables
import java.io.*;

class Main {
    static class Quiet implements AutoCloseable {
        public void close() {}
        void use() {}
    }

    void f(Quiet q, final Quiet fin) {
        try (q) { q.use(); }
        try (fin; var a = new Quiet(); Quiet b = a) { b.use(); }
        try (var c = new Quiet()) {
            c = null; // ERROR resource is final
        }
        try (var d = new Quiet()) {}
        d.use(); // ERROR out of scope
        try (var e = new Quiet()) {}
        catch (RuntimeException ex) { e.use(); } // ERROR not in scope in catch
        try (String s = "x") {} // ERROR not AutoCloseable
        Quiet r = new Quiet();
        r = new Quiet();
        try (r) {} // ERROR not effectively final
        try (var n = null) {} // ERROR var cannot be null
    }
}
