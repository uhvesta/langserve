// 8.1.3 inner classes: static members are allowed since Java 16, static context has no this
class Outer {
    int inst;

    class Inner {
        static int count;
        static final String NAME = "n";
        static void reset() { count = 0; }
        record Pair(int a) {}
        static void bad() {
            int x = inst; // ERROR outer instance from static method
        }
        int ok() { return inst + count; }
    }

    static class Nested {
        void f() {
            int x = inst; // ERROR nested static has no outer instance
            new Inner(); // ERROR no enclosing instance
            new Outer().new Inner();
        }
    }

    static void s() {
        Inner.reset();
        Inner i = new Inner(); // ERROR non-static context
        int n = Inner.count + Inner.NAME.length();
        Object p = new Inner.Pair(1);
    }

    void m() {
        Inner i = new Inner();
        Outer.this.inst = i.ok();
        Object o = Nested.this; // ERROR Nested is not enclosing
        new Outer().new Nested(); // ERROR qualified new of a static class
    }
}
