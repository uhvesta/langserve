// 15.9.5 anonymous classes: new members are visible through var and on the creation expression
class Main {
    interface Greeter { String greet(); }

    void f() {
        var v = new Greeter() {
            int uses;
            public String greet() { uses++; return "hi"; }
            void reset() { uses = 0; }
        };
        v.reset();
        int u = v.uses;
                //^ def: 7
        Greeter g = v;
        g.greet();
        g.reset(); // ERROR Greeter has no reset
        new Object() { void once() {} }.once();
        var o = new Object() { int hidden = 3; };
        o.hidden += 1;
        Object plain = o;
        plain.hidden = 1; // ERROR Object has no hidden
    }

    void args() {
        abstract class Sized {
            final int size;
            Sized(int size) { this.size = size; }
            abstract int twice();
        }
        var s = new Sized(4) {
            int twice() { return size * 2; }
        };
        int t = s.twice() + s.size;
        new Sized("4") { // ERROR no constructor takes a String
            int twice() { return 0; }
        };
        new Greeter(1) { // ERROR interfaces take no arguments
            public String greet() { return ""; }
        };
    }
}
