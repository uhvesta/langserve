// 3.9: `not`, `and`, `or`, `is` and `in` are names in Java
import java.util.function.*;

class Main {
    static boolean not(boolean b) { return !b; }
    static boolean f(boolean not, java.util.Set<String> and, String or) {
        boolean x = not ^ and.contains(or);
        boolean y = !and.contains(or) || not(x) || x;
        if (or == null || and.contains(or)) not ^= true;
        var z = not(x);
          //^ type: boolean
        var in = not;
          //^ type: boolean
        return !not ? z : in;
    }
}
