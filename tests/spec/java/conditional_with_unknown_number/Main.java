import lib.Value;

// Both arms are made one numeric type before the whole is boxed (JLS 15.25.2), and that of the first is not known.
class Main {
    void ok(boolean b, Value v) {
        Long a = b ? v.get() : -1;
    }

    void no(boolean b) {
        Long a = b ? 2 : -1; // ERROR
    }
}
