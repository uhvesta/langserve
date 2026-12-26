// 8.1.3 local classes capture only effectively final locals and may be generic
class Main {
    int field;

    void f(int p, int q) {
        int a = 1;
        int b = 2;
        b++;
        final int c;
        if (p > 0) c = 1; else c = 2;
        class Local<T> {
            T value;
            int sum() { return a + c + p + field; }
        }
        q = 3;
        var l = new Local<String>();
        l.value = "s";
        int n = l.sum();
        interface Op { int run(int x); }
        record Held(int v) {
            int twice() { return v * 2; }
            int leak() { return a; } // ERROR record is implicitly static
        }
        enum Color { RED; int f() { return p; } } // ERROR enum is implicitly static
        Op op = x -> x + a;
        Held h = new Held(op.run(a));
    }

    void g() {
        Local x = null; // ERROR local class is out of scope
        new Object() {
            class In {}
            In make() { return new In(); }
        }.make();
    }
}
