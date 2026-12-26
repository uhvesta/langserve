// 15.20.2 instanceof operand compatibility and reifiability
import java.util.*;

class Main {
    static final class F {}
    interface I {}

    void f(Object o, List<Integer> li, Number n, F fin) {
        if (o instanceof List<?> l) l.size();
        if (o instanceof List<String> ls) {} // ERROR not safely castable
        if (li instanceof ArrayList<Integer> al) al.trimToSize();
        if (li instanceof LinkedList<String> x) {} // ERROR provably distinct
        if (n instanceof Integer k) k++;
        if (n instanceof String s) {} // ERROR unrelated
        if (fin instanceof I) {} // ERROR final class does not implement I
        if (o instanceof int[] a) a[0] = 1;
        if (n instanceof Object any) any.hashCode();
        String str = "x";
        if (str instanceof String same) same.length();
        if (o instanceof final String fs) fs.length();
        if (o instanceof String w) w = "reassign";
        int p = 0;
        if (p instanceof Integer) {} // ERROR primitive operand
    }
}
