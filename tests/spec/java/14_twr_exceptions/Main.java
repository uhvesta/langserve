// 14.20.3 the implicit close call contributes checked exceptions
import java.io.*;

class Main {
    static class Loud implements AutoCloseable {
        public void close() throws Exception {}
    }
    static class Narrow implements AutoCloseable {
        public void close() throws IOException {}
    }

    void a() {
        try (var x = new Loud()) {} // ERROR close may throw Exception
    }
    void b() throws Exception {
        try (var x = new Loud()) {}
    }
    void c() {
        try (var x = new Narrow()) {}
        catch (IOException e) {}
    }
    void d(Narrow n) {
        try (n) {} // ERROR close may throw IOException
    }
    <T extends Closeable> void e(T t) throws IOException {
        try (t) {}
    }
    void f() {
        try (var x = new Narrow()) {} // ERROR IOException not fully caught
        catch (FileNotFoundException e) {}
    }
}
