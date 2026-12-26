// 9.4 static interface methods are not inherited, private ones stay inside
interface Util {
    int LIMIT = 10;
    static int twice(int x) { return x * 2; }
    private int secret() { return LIMIT; }
    private static int hidden() { return 1; }
    default int open() { return secret() + hidden() + twice(1); }
}

interface Sub extends Util {
    default int f() {
        int a = twice(1); // ERROR static interface method is not inherited
        int b = Util.twice(1);
        int c = Sub.twice(1); // ERROR not through a subinterface
        int d = LIMIT + Sub.LIMIT;
        secret(); // ERROR private
        return open();
    }
}

class Impl implements Util {
    void g(Util u) {
        int a = twice(1); // ERROR not inherited by the class
        int b = LIMIT + Impl.LIMIT;
        int c = u.twice(1); // ERROR not through an instance
        u.open();
        Util.hidden(); // ERROR private
        LIMIT = 1; // ERROR constant
    }
}
