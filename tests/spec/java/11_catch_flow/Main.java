// 11.2.3 a catch is an error when an earlier one covers it or the checked type cannot arise
import java.io.*;

class Main {
    static void io() throws IOException {}
    static void fnf() throws FileNotFoundException {}
    static void nothing() {}

    void f() {
        try { io(); }
        catch (FileNotFoundException e) {}
        catch (IOException e) {}
        try { io(); }
        catch (IOException e) {}
        catch (FileNotFoundException e) {} // ERROR already caught
        try { nothing(); }
        catch (IOException e) {} // ERROR never thrown in the try
        try { fnf(); }
        catch (FileNotFoundException e) {}
        catch (IOException e) {}
        try { fnf(); }
        catch (EOFException e) {} // ERROR never thrown, and FileNotFoundException stays unreported
        catch (FileNotFoundException e) {}
        try { nothing(); }
        catch (Exception e) {}
        catch (Throwable t) {}
        try { io(); }
        catch (IOException | RuntimeException e) {
            e = null; // ERROR multi-catch parameter is final
        }
    }
}
