// 15.11 and 6.5 field access on expressions, types and qualified this
class Main {
    static int s = 1;
    int i = 2;
    Main next;

    class Inner {
        int i = 3;
        class Deeper {
            String i = "4";
            void f() {
                var a = i;
                  //^ type: String
                var b = Inner.this.i;
                  //^ type: int
                var c = Main.this.next.i;
                  //^ type: int
                Main.this.i.length(); // ERROR int has no members
                this.i.length();
            }
        }
    }

    void f(Main m) {
        int x = m.s + Main.s + m.next.next.s;
        int y = Main.i; // ERROR instance field from type name
        int z = m.missing; // ERROR unknown field
        int w = missing.i; // ERROR unknown name
        Main.Inner.Deeper d = m.new Inner().new Deeper();
        d.i.length();
        int q = getMain().s;
        null.toString(); // ERROR null dereference
    }

    Main getMain() { return this; }
}
