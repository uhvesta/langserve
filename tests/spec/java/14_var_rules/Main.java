// 14.4.1 local variable type inference: what var can infer and where it is not allowed
import java.util.*;

class Main {
    var field = 1; // ERROR var not allowed on a field

    void f(boolean b) {
        var a = 1;
        a = 2L; // ERROR a is int
        var l = new ArrayList<>();
          //^ type: ArrayList<Object>
        l.add("x");
        l.add(1);
        var n; // ERROR needs an initializer
        var m = null; // ERROR null has no type
        var fn = () -> 1; // ERROR lambda needs a target
        var ref = Main::new; // ERROR method reference needs a target
        var arr = new int[] {1};
        var x = 1, y = 2; // ERROR compound declaration
        var self = self + 1; // ERROR self reference
        var t = (Runnable) () -> {};
          //^ type: Runnable
        var c = b ? 1 : "s";
        for (var i = 0; i < 2; i++) i += 1;
        for (var e : List.of("a")) e.length();
        var v = f2(); // ERROR void
        var vr[] = new int[1]; // ERROR var with brackets
    }

    void f2() {}

    record var2() {}
    class var {} // ERROR var is not a type name
    int var = 3;
}
