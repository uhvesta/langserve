// 11.2 unreported checked exceptions from calls, constructors, initializers and lambdas
import java.io.*;
import java.util.concurrent.Callable;

class Res {
    Res() throws IOException {}
}

class Main {
    static void io() throws IOException {}
    static int num() throws Exception { return 1; }

    int field = num(); // ERROR unreported in field initializer
    static int sfield;
    static {
        try { sfield = num(); } catch (Exception e) {}
    }

    void f() {
        io(); // ERROR unreported IOException
        new Res(); // ERROR unreported IOException
        new Res() {}; // ERROR unreported through anonymous class
        Runnable r = () -> io(); // ERROR Runnable.run throws nothing
        Callable<Integer> c = () -> num();
        Callable<Res> d = Res::new;
        java.util.function.Supplier<Res> s = Res::new; // ERROR constructor throws
        new Object() {
            void g() throws IOException { io(); }
        };
    }

    void g() throws Exception {
        io();
        new Res();
        num();
        throw new Exception();
    }

    void h() {
        try { io(); } // ERROR IOException is not fully caught
        catch (FileNotFoundException e) {}
    }

    void i() {
        try (var r = new StringReader("")) {
            r.read(); // ERROR unreported IOException
        }
    }
}
