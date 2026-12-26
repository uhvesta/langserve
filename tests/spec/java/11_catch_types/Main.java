// 11.2 and 14.20 catch clauses: order, multi-catch and impossible checked exceptions
import java.io.*;

class Main {
    static void io() throws IOException {}
    static void nothing() {}

    void f() {
        try { nothing(); }
        catch (Exception e) {}
        try { nothing(); }
        catch (Throwable t) {}
        try { io(); }
        catch (FileNotFoundException | IOException e) {} // ERROR alternatives are related
        try { io(); }
        catch (Exception e) {
            e = new RuntimeException();
        }
        try { nothing(); }
        catch (String s) {} // ERROR not throwable
        try { nothing(); }
        catch (RuntimeException | Error e) {
            Throwable t = e;
            String m = e.getMessage();
        }
    }
}

class Gen<T> extends Exception {} // ERROR generic class may not extend Throwable
