// 16.9 blank final fields: constructors, initializers and reads before assignment
class Main {
    static class A {
        final int x;
        final int y;
        { y = 1; }
        A() { x = 1; }
        A(int v) { this(); }
        A(String s) {
            if (s.isEmpty()) x = 0;
            else throw new IllegalArgumentException();
        }
    }
    static class B {
        final int x;
        B(boolean b) {
            if (b) x = 1;
        } // ERROR x might not have been initialized
        B() {
            x = 2;
            x = 3; // ERROR already assigned
        }
    }
    static class C {
        final int x; // ERROR not initialized by the default constructor
    }
    static class D {
        static final int S;
        static final int T; // ERROR never assigned
        static { S = 1; }
        void set() {
            S = 2; // ERROR final static outside initializer
        }
    }
    static class E {
        final int x;
        final int y;
        E() {
            y = x + 1; // ERROR x not yet assigned
            x = 1;
        }
        int peek() { return x; }
    }
    static class F {
        final int x;
        F() {
            this.x = peek();
            Runnable r = () -> System.out.println(x);
        }
        int peek() { return x; }
    }
    static class G {
        final int x;
        G() {
            Runnable r = () -> System.out.println(x); // ERROR read in lambda before assignment
            x = 1;
        }
    }
}
