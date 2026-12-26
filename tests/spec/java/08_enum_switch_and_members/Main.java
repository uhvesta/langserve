// 8.9 nested enums are static, members and constants resolve inside and outside
class Main {
    int inst;

    enum Planet {
        MERCURY(1), VENUS(2);

        static Planet first = MERCURY;
        final int order;
        Planet next;

        Planet(int order) { this.order = order; }

        boolean inner() {
            return switch (this) {
                case MERCURY -> true;
                case VENUS -> order > 1;
            };
        }

        void bad() {
            inst = 1; // ERROR enum has no outer instance
        }
    }

    void f() {
        var p = Planet.VENUS;
          //^ type: Planet
        var all = Planet.values();
          //^ type: Planet[]
        int n = p.order + Planet.first.order;
        Planet q = VENUS; // ERROR constants need qualification
        p.name().length();
        Planet.MERCURY = null; // ERROR constant is final
    }
}
