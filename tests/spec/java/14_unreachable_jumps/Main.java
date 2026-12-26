// 14.22 statements after jumps, exhaustive switches and complete-less try
class Main {
    enum E { A, B }

    int a(int n) {
        return n;
        ; // ERROR unreachable
    }
    void b() {
        for (int i = 0; i < 1; i++) {
            break;
            ; // ERROR unreachable
        }
    }
    void c(int n) {
        if (n > 0) return;
        else return;
    }
    void c2(int n) {
        if (n > 0) return; else throw new RuntimeException();
        n++; // ERROR unreachable
    }
    void d(E e) {
        switch (e) {
            case A -> { return; }
            case B -> { return; }
        }
        d(e);
    }
    void d2(E e) {
        switch (e) {
            case A -> { return; }
            default -> { return; }
        }
        d2(e); // ERROR unreachable
    }
    void f() {
        try { throw new RuntimeException(); }
        finally { f(); }
    }
    void g() {
        synchronized (this) { throw new RuntimeException(); }
    }
    void h() {
        {
            throw new RuntimeException();
        }
    }
    void i() {
        label: {
            break label;
        }
        i();
    }
}
