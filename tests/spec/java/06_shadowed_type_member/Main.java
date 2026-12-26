// 6.5.2 reclassification: a simple name may be a variable, a type or a package
class Main {
    static class N {
        static N N;
        int v = 1;
        static int W = 2;
    }

    void f() {
        int a = N.W;
        int b = N.N.v;
        Object N = new Object();
        int c = N.W; // ERROR N is now the local Object
        Main.N n = null;
        N q = null;
        int d = q.v;
    }
}
