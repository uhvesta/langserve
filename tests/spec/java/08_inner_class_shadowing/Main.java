// 6.4 and 8.3 names inside nested classes: inherited members beat enclosing ones
class Base {
    String v = "base";
    static class Kind {}
    void run(int i) {}
}

class Main {
    int v = 1;
    static class Kind { int mine; }

    class Sub extends Base {
        void f() {
            var a = v;
              //^ type: String
            var b = Main.this.v;
              //^ type: int
            Kind k = new Kind();
            k.mine = 1; // ERROR inherited Base.Kind hides Main.Kind
            Main.Kind m = new Main.Kind();
            m.mine = 1;
            run(1);
        }
    }

    void g() {
        Kind k = new Kind();
        k.mine = 2;
        new Base() {
            void h() {
                v.length();
              //^ def: 3
            }
        };
    }
}
