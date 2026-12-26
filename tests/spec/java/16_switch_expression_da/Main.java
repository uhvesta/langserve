// 16.1.9 definite assignment through switch expressions and yield
class Main {
    enum E { A, B }

    void f(E e, int n) {
        int v;
        int r = switch (e) {
            case A -> { v = 1; yield v; }
            case B -> (v = 2);
        };
        int w = v;
        int u;
        boolean b = switch (n) {
            case 0 -> { u = 1; yield true; }
            default -> false;
        };
        if (b) { int x = u; } // ERROR assigned on one arm only
        int t;
        boolean c = switch (n) {
            case 0 -> { t = 1; yield true; }
            default -> false;
        };
        int p;
        switch (e) {
            case A -> p = 1;
            case B -> p = 2;
        }
        int q = p; // ERROR a classic enum switch is not exhaustive
        final int z;
        switch (n) {
            case 0 -> z = 1;
            default -> z = 2;
        }
        z = 3; // ERROR already assigned
    }
}
