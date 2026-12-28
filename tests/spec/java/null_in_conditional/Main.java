// 15.25: `b ? true : null` has type Boolean, which unboxes
class Main {
    static boolean f(Main d) { return d != null ? d.g() : null; }
    static int h(Main d) { return d == null ? null : d.n; }
    boolean g() { return n > 1; }
    int n;
    static boolean i(Main d) { return d != null ? "s" : null; } // ERROR String is not a boolean
}
