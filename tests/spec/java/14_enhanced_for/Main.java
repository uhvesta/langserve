// 14.14.2 the enhanced for statement: iterable types, element conversion and scope
import java.util.*;

class Main {
    static class Range implements Iterable<Integer> {
        public Iterator<Integer> iterator() { return null; }
    }

    void f(Range r, List<? extends Number> ns, Map<String, Integer> m, Iterator<String> it) {
        for (int i : r) {}
        for (long l : r) {}
        for (Integer i : r) {}
        for (String s : r) {} // ERROR Integer
        for (Number n : ns) {}
        for (var n : ns) n.intValue();
        for (Integer i : ns) {} // ERROR Number
        for (var e : m.entrySet()) {
            int x = e.getValue() + e.getKey().length();
        }
        for (var s : it) {} // ERROR Iterator is not Iterable
        for (Object o : m) {} // ERROR Map is not Iterable
        for (char c : "abc".toCharArray()) {}
        for (char c : "abc") {} // ERROR String is not Iterable
        for (String r2 : m.keySet()) {
            String m2 = r2;
        }
        r2 = ""; // ERROR out of scope
        for (Object ns2 : new Object[] {ns}) {}
    }
}
