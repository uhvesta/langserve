// 14.7 labels: break and continue targets, label scope and name spaces
class Main {
    void f(int n) {
        int a = 0;
        a: for (;;) { if (n > a) break a; else continue a; }
    }
    void g() {
        x: { break x; }
        x: { break x; }
        y: { y: ; } // ERROR label already in use
    }
    void h() {
        b: { continue b; } // ERROR not a loop label
    }
    void i() {
        for (;;) { break nowhere; } // ERROR undefined label
    }
    void j(int n) {
        break; // ERROR break outside switch or loop
    }
    void k(int n) {
        if (n > 0) continue; // ERROR continue outside loop
    }
    void l() {
        out: for (;;) {
            Runnable r = () -> { break out; }; // ERROR label not visible in lambda
            break;
        }
    }
    void m(int n) {
        lbl: switch (n) {
            case 1: break lbl;
            default: break;
        }
        switch (n) {
            case 1: continue; // ERROR continue in switch outside loop
        }
        for (;;) {
            new Object() {
                void q() { break; } // ERROR cannot leave the class body
            };
            break;
        }
    }
}
