// 11.2 and 18.1.3 the inferred thrown type is the declared argument, a narrower catch is not enough
import java.io.*;

class Main {
    interface Action<R, X extends Throwable> { R run() throws X; }

    static class Reader implements Action<String, IOException> {
        public String run() throws FileNotFoundException { return ""; }
    }

    static <R, X extends Exception> R call(Action<R, X> a) throws X { return a.run(); }

    void f(Reader r) {
        try { call(r); } // ERROR IOException is not caught
        catch (FileNotFoundException e) {}
        try { r.run(); }
        catch (FileNotFoundException e) {}
    }
}
