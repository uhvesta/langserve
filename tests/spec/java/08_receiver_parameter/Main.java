// 8.4: a receiver parameter is no parameter
class Main {
    class In {
        In() { inc(); }
        In(Main Main.this, int k) { }
        private void inc(In this) { }
        int add(In this, int n) { return n; }
    }
    void f(Main this) { new In().add(1); f(); new In(3); }
    void g(Main this, String... ss) { g(); g("a", "b"); }
    void bad() { new In().add(); } // ERROR an argument is missing
}
