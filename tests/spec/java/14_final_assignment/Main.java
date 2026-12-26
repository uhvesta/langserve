// 16 definite unassignment: blank finals assigned once, never in loops
class Main {
    void a(boolean x) {
        final int v;
        if (x) v = 1; else v = 2;
        v = 3; // ERROR might already have been assigned
    }
    void b() {
        final int v;
        for (int i = 0; i < 3; i++) {
            v = i; // ERROR might be assigned in loop
        }
    }
    void c(boolean x) {
        final int v;
        while (x) {
            v = 1;
            break;
        }
    }
    void d(int n) {
        final int v;
        switch (n) {
            case 0:
                v = 1;
            default:
                v = 2; // ERROR fall through assigns twice
        }
    }
    void e(int n) {
        final int v;
        switch (n) {
            case 0 -> v = 1;
            default -> v = 2;
        }
        int w = v;
    }
    void f(final int p) {
        p = 1; // ERROR final parameter
    }
    void g(boolean x) {
        final int v;
        if (x && (v = 1) > 0) {}
        v = 2; // ERROR might already have been assigned
    }
    void h() {
        for (final int i = 0; i < 1;) {
            i++; // ERROR final loop variable
        }
        for (final String s : new String[0]) {
            s = null; // ERROR final
        }
    }
}
