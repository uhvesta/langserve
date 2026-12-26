// 6.6 access: private members are open inside the top level class, including nestmates
class Main {
    private int secret = 1;

    static class A {
        private int a = 2;
        private static String sa() { return "a"; }
        private class Deep { private long d = 3; }
    }

    static class B extends A {
        void peek(B other) {
            int x = a; // ERROR private field is not inherited
            int y = ((A) other).a;
            int z = other.a; // ERROR not a member of B
            String s = sa(); // ERROR private static method is not inherited
            String t = A.sa();
        }
    }

    void f() {
        A a = new A();
        int v = a.a;
        long w = a.new Deep().d;
        Other.open();
        Other o = new Other();
        o.hidden = 1; // ERROR private in Other
        Other.Secret s = null; // ERROR private member type
        new Single(); // ERROR private constructor
        Single x = Single.make();
    }
}

class Other {
    private int hidden;
    static void open() {
        int n = new Main().secret; // ERROR private in Main
    }
    private static class Secret {}
}

class Single {
    private Single() {}
    static Single make() { return new Single(); }
}
