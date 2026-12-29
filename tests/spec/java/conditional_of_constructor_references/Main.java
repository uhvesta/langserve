import java.util.function.BiFunction;

// Each arm says something of the type parameter, which is not its bound then (JLS 15.25.3, 18.2.1).
class Main {
    static class Base extends RuntimeException {
        Base(String m, Throwable c) {}
    }

    static class Gone extends Base {
        Gone(String m, Throwable c) { super(m, c); }
    }

    static class Refused extends Base {
        Refused(String m, Throwable c) { super(m, c); }
    }

    static class Checked extends Exception {
        Checked(String m, Throwable c) {}
    }

    static <T extends Throwable> T log(Throwable c, BiFunction<String, Throwable, T> f) { return null; }

    void ok(RuntimeException e, boolean b) {
        if (b) { throw log(e, b ? Gone::new : Base::new); }
        throw log(e, b ? Gone::new : Refused::new);
    }

    void no(RuntimeException e, boolean b) {
        throw log(e, b ? Gone::new : Checked::new); // ERROR
    }
}
