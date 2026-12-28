// 8.8.7: a constructor's prologue: statements before this(..) and super(..)
class Main {
    final String s;
    final int n;
    Main(String s, int n) { this.s = s; this.n = n; }
    Main(String s) {
        String k = s.trim();
        this(k, 1);
    }
    Main(int n) {
        String str;
        if (n == 0) { str = ""; } else { str = "x"; }
        this(str, n);
    }
    static class B extends Main {
        final int m;
        B(int k) {
            if (k < 0) throw new IllegalArgumentException();
            m = k;
            super("b", k);
        }
        B() {
            super("b", 1);
        } // ERROR m is not assigned
    }
}
