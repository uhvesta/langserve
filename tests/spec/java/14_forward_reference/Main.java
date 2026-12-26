// 8.3.3 illegal forward references in initializers, and the forms that are allowed
class Main {
    int a = b + 1; // ERROR illegal forward reference
    int b = 1;
    int c = this.d + 1;
    int d = 1;
    int e = get();
    int f = 2;
    static int g = Main.h;
    static int h = 1;
    static {
        i = 5;
    }
    static int i;
    static {
        k = 1;
        int n = k; // ERROR forward reference
        int m = Main.k;
    }
    static int k;
    Runnable r = () -> System.out.println(z); // ERROR forward reference inside a lambda body
    Object o = new Object() {
        int q = z;
    };
    int z = 3;
    int self = self + 1; // ERROR self reference
    int get() { return f; }

    enum E {
        X, Y;
        static final int N = 2;
        static E first = X;
    }
}
