// 11.2 and 18.1.3 generic throws clauses infer the thrown type from the lambda body
import java.io.*;

class Main {
    interface Task<E extends Exception> { void run() throws E; }

    static <E extends Exception> void exec(Task<E> t) throws E { t.run(); }

    static <T extends Throwable> void sneaky(Throwable t) throws T { throw (T) t; }

    static void io() throws IOException {}

    void f() {
        exec(() -> {});
        exec(() -> { throw new IllegalStateException(); });
        exec(() -> io()); // ERROR inferred as IOException
        exec(Main::io); // ERROR inferred as IOException
        Main.<RuntimeException>exec(() -> {});
        Main.<RuntimeException>exec(() -> io()); // ERROR lambda may not throw IOException
        sneaky(new IOException());
    }

    void g() throws IOException {
        exec(() -> io());
        Task<IOException> t = Main::io;
        exec(t);
    }

    <X extends IOException> void h(Task<X> t) {
        try { t.run(); }
        catch (FileNotFoundException e) {}
        catch (IOException e) {}
    }

    void i(Task<InterruptedException> t) {
        try { exec(t); }
        catch (InterruptedException e) {}
    }
}
