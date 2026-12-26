// 14.22 reachability of statements after loops with constant conditions and breaks
class Main {
    void a() {
        while (true) {}
    }
    void b() {
        for (;;) {}
        ; // ERROR unreachable
    }
    void c(boolean x) {
        while (true) { if (x) break; }
        c(x);
    }
    void d() {
        final boolean yes = true;
        while (yes) {}
        d(); // ERROR unreachable after constant loop
    }
    void e() {
        boolean yes = true;
        while (yes) {}
        e();
    }
    void f() {
        while (false) { f(); } // ERROR body unreachable
    }
    void g() {
        for (; false;) { g(); } // ERROR body unreachable
    }
    void h() {
        if (false) { h(); }
        do {} while (false);
        h();
    }
    void i(int n) {
        do { if (n > 0) continue; return; } while (true);
    }
    void j() {
        outer:
        while (true) {
            while (true) { break outer; }
        }
        j();
    }
    void k() {
        while (true) {
            try { return; }
            finally { continue; }
        }
    }
    void l() {
        while (true) {
            try { break; }
            finally { return; }
        }
        l(); // ERROR finally swallows the break
    }
}
