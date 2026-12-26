// 15.12.2.5 most specific among applicable methods, with null and generic methods
import java.util.*;

class Main {
    static int a(Object o) { return 0; }
    static String a(String s) { return ""; }

    static int b(String s) { return 0; }
    static String b(Integer i) { return ""; }

    static int c(Object[] o) { return 0; }
    static String c(Object o) { return ""; }

    static <T> int d(T t) { return 0; }
    static String d(Number n) { return ""; }

    static int e(Collection<?> c) { return 0; }
    static String e(List<?> l) { return ""; }

    static <T extends Comparable<T>> int f(T t) { return 0; }
    static <T> String f(T t) { return ""; }

    static int g(String s, Object o) { return 0; }
    static int g(Object o, String s) { return 0; }

    void run() {
        var x = a(null);
          //^ type: String
        b(null); // ERROR ambiguous
        b((String) null);
        var y = c(null);
          //^ type: int
        var z = d(1);
          //^ type: String
        var w = d("s");
          //^ type: int
        var v = e(new ArrayList<>());
          //^ type: String
        var u = f("s");
          //^ type: int
        var t = f(new Object());
          //^ type: String
        g("a", "b"); // ERROR ambiguous
        g("a", 1);
        g(1, "b");
        g(1, 2); // ERROR inapplicable
    }
}
