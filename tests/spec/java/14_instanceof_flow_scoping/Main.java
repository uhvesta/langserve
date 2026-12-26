// 6.3.1 flow scoping of pattern bindings
class Main {
    String s = "field";
    int i;

    void a(Object o) {
        if (!(o instanceof String s)) {
            s.length();
            int n = s.length();
            return;
        }
        s.isEmpty();
      //^ def: 7
    }
    void b(Object o) {
        if (o instanceof Integer i && i > 0) {
            i.intValue();
        }
        i++;
    }
    void c(Object o) {
        if (o instanceof Integer n || o == null) {
            n.intValue(); // ERROR binding not definitely matched
        }
    }
    void d(Object o) {
        while (!(o instanceof Long l)) {
            o = 1L;
        }
        l.longValue();
    }
    void e(Object o) {
        boolean r = o instanceof Character ch ? ch > 'a' : false;
        ch.charValue(); // ERROR out of scope
    }
    void f(Object o) {
        if (!(o instanceof Double d)) {}
        else d.isNaN();
        d.isNaN(); // ERROR if completes normally both ways
    }
    void g(Object o) {
        if (o instanceof Byte bt && o instanceof Short bt) {} // ERROR binding declared twice
    }
    void h(Object o) {
        for (; !(o instanceof String str); o = "") {}
        str.length();
    }
    void i(Object o) {
        if (!(o instanceof String t)) throw new RuntimeException();
        String t = "again"; // ERROR binding t is in scope
    }
}
