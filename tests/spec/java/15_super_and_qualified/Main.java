// 15.12.1 super forms: abstract targets, outer super and interface super
class Base {
    String name() { return "b"; }
}

abstract class Abs extends Base {
    abstract void go();
}

interface I { default int n() { return 1; } }

class Main extends Base {
    String name() { return "m"; }

    class Inner {
        String f() { return Main.super.name() + Main.this.name(); }
    }

    static class K extends Abs {
        void go() {
            super.go(); // ERROR abstract method cannot be invoked through super
            super.name();
        }
    }

    static class L implements I {
        public int n() { return I.super.n() + 1; }
        static void s() {
            super.hashCode(); // ERROR super in static context
        }
    }

    static class M extends Base {
        int f() {
            super.missing(); // ERROR unknown
            Object o = super.name();
            return super.hashCode();
        }
    }
}
