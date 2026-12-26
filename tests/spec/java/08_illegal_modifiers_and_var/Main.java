// 8.1, 8.8, 9.6, and 14.4.1 illegal modifiers and restricted 'var' positions
import java.util.*;

synchronized class BadClass {} // ERROR modifier synchronized not allowed

@interface BadAnn {
    protected int a(); // ERROR modifier protected not allowed
    final int b() default 1; // ERROR modifier final not allowed
}

class Main {
    strictfp Main() {} // ERROR modifier strictfp not allowed

    var ret() { return 1; } // ERROR var not allowed here
    void param(var x) {} // ERROR var not allowed here

    void f() {
        List<var> l = null; // ERROR var not allowed here
        try {} catch (var e) {} // ERROR var not allowed here
    }
}
