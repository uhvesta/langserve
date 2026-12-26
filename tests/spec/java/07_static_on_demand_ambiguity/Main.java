// 7.5.4 fields of two static on-demand imports are ambiguous, methods overload together
import static s.A.*;
import static s.B.*;

class Main {
    void f() {
        run(1);
      //^ def: s/A.java:6
        run("x");
      //^ def: s/B.java:6
        stop(2);
        Kind k = new Kind();
        int n = LIMIT; // ERROR ambiguous reference
    }

    static int LIMIT2 = 0;

    static class Inner {
        int LIMIT = 5;
        int g() { return LIMIT; }
    }
}
