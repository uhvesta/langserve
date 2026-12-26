// 8.4.7 a value method may not complete normally
class Main {
    enum E { A, B }
    sealed interface S permits P, Q {}
    record P() implements S {}
    record Q() implements S {}

    int a(boolean x) {
        if (x) return 1;
    } // ERROR missing return
    int b(boolean x) {
        if (x) return 1; else return 2;
    }
    int c() {
        while (true) {}
    }
    int d(boolean x) {
        while (true) { if (x) break; }
    } // ERROR missing return
    int e(E e) {
        switch (e) {
            case A: return 1;
            case B: return 2;
        }
    } // ERROR old switch statement need not be exhaustive
    int f(E e) {
        switch (e) {
            case A -> { return 1; }
            case B -> { return 2; }
        }
    } // ERROR arrows alone do not make it exhaustive
    int g(S s) {
        switch (s) {
            case P p -> { return 1; }
            case Q q -> { return 2; }
        }
    }
    int h(E e) {
        switch (e) {
            case A, B -> { return 1; }
            case null -> { return 0; }
        }
    }
    int i(int n) {
        for (;;) { return n; }
    }
    int j() {
        try { return 1; }
        catch (RuntimeException ex) { throw ex; }
    }
    int k() {
        try { throw new Exception(); }
        catch (Exception ex) {}
    } // ERROR catch falls through
    Runnable r = () -> {};
    java.util.function.Supplier<Integer> s = () -> { while (true) {} };
}
