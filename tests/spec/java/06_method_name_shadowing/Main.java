// 6.4.1 and 15.12.1 a method name in an inner class hides every outer overload
class Main {
    void log(String s) {}
    void log(int a, int b) {}
    static void util(int n) {}

    class Inner {
        void log() {}

        void use() {
            log();
            log("x"); // ERROR outer log is shadowed by name
            Main.this.log("x");
            util(1);
        }
    }

    class Heir extends Base {
        void use() {
            util(2);
            tag(3); // ERROR inherited tag(String) hides the outer tag(int)
            log("s");
        }
    }

    void tag(int i) {}

    class Base {
        void tag(String s) {}
    }

    void anon() {
        new Object() {
            void go() {
                toString();
                wait0();
                log("ok");
            }
            void wait0() {}
        };
    }

    public String toString(int radix) { return ""; }

    void s() {
        new Object() {
            void go() {
                toString(2); // ERROR Object.toString shadows the outer one
            }
        };
    }
}
