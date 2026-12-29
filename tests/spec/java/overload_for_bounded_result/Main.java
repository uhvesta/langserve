// What `options()` gives is some subtype of Options, never a Short (JLS 18.5.2.1).
class Main {
    static class Options {}

    interface Table {
        <F extends Options> F options();
    }

    static void same(Short a, Short b) {}

    static void same(short a, short b) {}

    static void same(Object a, Object b) {}

    static void only(Short a) {}

    void ok(Table a, Table b) {
        same(a.options(), b.options());
    }

    void no(Table a) {
        only(a.options()); // ERROR
    }
}
