// 15.12.2.4 variable arity: element conversion, arrays passed through, ambiguity
import java.util.*;

class Main {
    static int sum(int first, int... rest) { return first; }
    static void objs(Object... a) {}
    static void v(int... a) {}
    static void v(long... a) {}
    static void w(int... a) {}
    static void w(boolean... a) {}
    static void s(String f, Object... a) {}
    static void s(String f, String... a) {}
    @SafeVarargs static <T> List<T> list(T... a) { return null; }

    void f() {
        sum(1);
        sum(1, 2, 'c');
        sum(1, new int[] {2});
        sum(1, new int[0], 2); // ERROR array mixed with elements
        sum(); // ERROR first is required
        sum(1, 2L); // ERROR long element
        objs();
        objs(null, null);
        objs(new int[0]);
        objs(new String[0]);
        v(1, 2);
        v();
        w(); // ERROR ambiguous int and boolean varargs
        w(1);
        w(true);
        s("f", "a", "b");
        s("f", 1);
        var a = list(1, 2);
          //^ type: List<Integer>
        var b = list("a", "b");
          //^ type: List<String>
        List<Number> n = list(1, 2.0);
        List<String> bad = list("a", 1); // ERROR Integer element
        String fmt = String.format("%d %d", 1, 2);
    }
}
