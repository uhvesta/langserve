// JLS 15.11.2 / 15.12.1 / 15.9 / 8.4.1 / 18.4: qualified super, raw outer inner new, static local class, static receiver, thrown type-var
class Main<U> {
    class Other {
        int u = 1;
        int m() { return 1; }
    }
    class Base {
        int u = 1;
        int m() { return 1; }
    }
    class Foo<V> {
        Foo(V x) {}
    }

    class Sub extends Base {
        int bad() {
            int a = Other.super.m(); // ERROR not an enclosing class
            int b = Other.super.u; // ERROR not an enclosing class
            return a + b;
        }
    }

    void rawInner(Main n) {
        Main<?>.Foo<String> f = n.new Foo<>(""); // ERROR improperly formed type
    }

    void staticLocal() {
        class Local {
            static class Nested {
                void bad() {
                    new Local(); // ERROR non-static variable this
                    class SubLocal extends Local {} // ERROR enclosing instance
                }
            }
        }
    }

    static void staticRecv(Main<U> this) {} // ERROR receiver parameter not applicable

    <Z extends Throwable> Z thrownT() throws Z { return null; }
    <Z extends Throwable> void thrownClass(Class<? super Z> c) throws Z {}

    void okThrown() {
        Throwable t = thrownT();
        thrownClass(Exception.class);
        thrownClass(Throwable.class);
        thrownClass(Object.class);
    }

    void badThrown() {
        java.io.IOException io = thrownT(); // ERROR unreported exception
        thrownClass(Runnable.class); // ERROR unreported exception
    }

    static class A { public void a1() {} }
    static class B extends A { public void b1() {} }
    interface I {}
    interface I1 { void i1(); }
    static class C<W extends B & I1, T extends W> {
        T t;
        W w;
    }
    static void okCapture(C<? extends A, ? extends I> arg) {
        arg.t.a1();
        arg.t.b1();
        arg.t.i1();
        arg.w.a1();
        arg.w.b1();
        arg.w.i1();
    }
}
