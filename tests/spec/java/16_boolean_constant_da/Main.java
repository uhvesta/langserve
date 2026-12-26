// 16.1 boolean expressions: assigned when true and when false
class Main {
    void f(boolean x, boolean y) {
        boolean b;
        if (x && (b = y)) { boolean c = b; }
        int k;
        if ((k = 1) > 0 || x) {}
        int m = k;
        int n;
        boolean t = x ? (n = 1) > 0 : (n = 2) > 0;
        int o = n;
        int p;
        if (x ? (p = 1) > 0 : false) { int q = p; }
        int r;
        while (!(x && (r = 1) > 0)) {}
        int s = r;
        int u;
        for (;;) {
            if (x) { u = 1; break; }
        }
        int v = u;
    }
    void g(boolean x) {
        int a;
        if (x ? (a = 1) > 0 : y()) {
            int b = a; // ERROR false arm may make it true
        }
        int c;
        boolean d = x & (c = 1) > 0;
        int e = c;
        int h;
        boolean i = x | y() && (h = 1) > 0;
        int j = h; // ERROR short circuit
    }
    boolean y() { return true; }
}
