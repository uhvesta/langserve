// 8.4.8.3 and 11 throws clauses with type variables under inheritance
import java.io.*;

class Main {
    interface Action<R, X extends Throwable> { R run() throws X; }

    static class Reader implements Action<String, IOException> {
        public String run() throws FileNotFoundException { return ""; }
    }

    static class Silent implements Action<String, RuntimeException> {
        public String run() { return ""; }
    }

    static class Wrong implements Action<String, RuntimeException> {
        public String run() throws IOException { return ""; } // ERROR exceeds RuntimeException
    }

    static <R, X extends Exception> R call(Action<R, X> a) throws X { return a.run(); }

    void f(Reader r, Silent s) {
        call(s);
        String t = call(s);
        try { call(r); }
        catch (IOException e) {}
        try { r.run(); }
        catch (FileNotFoundException e) {}
    }
}
