// 15.16 casts of lambdas and intersections, 15.8 class literals and this
import java.util.function.*;
import java.io.Serializable;

class Main {
    void f() {
        Object r = (Runnable) () -> {};
        Object s = (Supplier<String> & Serializable) () -> "";
        var n = ((Function<Integer, Integer>) x -> x + 1).apply(2);
          //^ type: Integer
        Class<Main> c = Main.class;
        Class<Integer> p = int.class;
        Class<int[]> q = int[].class;
        Class<?> u = java.util.List.class;
        Class<String> bad = Object.class; // ERROR Class<Object>
        var v = void.class;
        Class<? extends String> g = "x".getClass();
        Class<? extends Main> h = getClass();
        Class<Main> i = getClass(); // ERROR wildcard capture
        Object l = (Object) () -> {}; // ERROR Object is not functional
        double d = (double) 1 + (+2);
        Integer m = (Integer) +3; // ERROR parsed as a sum with a name called Integer
    }
}
