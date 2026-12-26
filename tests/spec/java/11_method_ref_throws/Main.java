// 15.13 and 15.27.3 a method reference or lambda may not throw what the target does not allow
import java.io.*;
import java.util.function.*;

class Res {
    Res() throws IOException {}
    void flush() throws IOException {}
}

class Main {
    interface Maker { Res make() throws IOException; }

    void f() {
        Maker ok = Res::new;
        Supplier<Res> s = Res::new; // ERROR constructor throws
        Consumer<Res> c = Res::flush; // ERROR flush throws
    }
}
