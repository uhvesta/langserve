// 11.2.2 rethrowing an effectively final catch parameter throws only what the try could
import java.io.*;

class Main {
    static class A extends Exception {}
    static class B extends Exception {}

    static void both(boolean x) throws A, B {
        if (x) throw new A();
        throw new B();
    }

    void precise(boolean x) throws A, B {
        try { both(x); }
        catch (Exception e) { throw e; }
    }

    void preciseFinal(boolean x) throws A, B {
        try { both(x); }
        catch (final Throwable t) { throw t; }
    }

    void reassigned(boolean x) throws A, B {
        try { both(x); }
        catch (Exception e) {
            if (x) e = new Exception();
            throw e; // ERROR no longer precise, so Exception
        }
    }

    void narrower(boolean x) throws A {
        try { both(x); }
        catch (B b) {}
        catch (Exception e) { throw e; }
    }

    void missing(boolean x) throws A {
        try { both(x); }
        catch (Exception e) {
            throw e; // ERROR B is not declared
        }
    }

    void unchecked() {
        try { System.out.println(); }
        catch (Exception e) { throw e; }
    }

    void alias(boolean x) throws A, B {
        try { both(x); }
        catch (Exception e) {
            Exception other = e;
            throw other; // ERROR a copy has the declared type Exception
        }
    }

    void nested(boolean x) throws B {
        try {
            try { both(x); }
            catch (Exception e) { throw e; }
        } catch (A a) {}
    }
}
