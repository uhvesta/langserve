// 15.29 and 14.22 constant boolean expressions make loops endless
class Main {
    static final boolean NO = !(1 < 2);

    void g() {
        final boolean on = 1 < 2 && !false;
        while (on) {}
        ; // ERROR unreachable
    }

    void h(boolean p) {
        while (p || true) { break; }
        boolean off = false;
        while (off) {}
        while (NO) {} // ERROR body unreachable
    }

    void i() {
        while ("a" + 1 == "a1") {}
        i(); // ERROR unreachable
    }
}
