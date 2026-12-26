// 4.10 subtyping of parameterized types, arrays and wildcards containment
import java.util.*;

class Main {
    static void take(List<? extends Number> l) {}
    static void sink(List<? super Integer> l) {}

    public static void main(String[] args) {
        List<Integer> ints = new ArrayList<>();
        List<Number> nums = ints; // ERROR invariant
        List<? extends Number> up = ints;
        List<? super Integer> down = new ArrayList<Object>();
        List<? extends Object> any = up;
        List<?> q = down;
        Collection<? extends Number> c = up;
        take(ints);
        take(down); // ERROR super wildcard may hold anything
        sink(down);
        sink(up); // ERROR extends wildcard
        List<List<?>> deep = new ArrayList<>();
        deep.add(ints);
        List<List<Integer>> li = new ArrayList<>();
        List<? extends List<?>> ok = li;
        List<List<?>> bad = li; // ERROR nested wildcard is not containment
        Number[] arr = new Integer[1];
        Object o = arr;
        Cloneable cl = arr;
        Integer[] back = arr; // ERROR needs cast
        Integer[] cast = (Integer[]) arr;
        int[] prim = new int[0];
        Object[] objs = prim; // ERROR int[] is not Object[]
        Object[] nested = new int[0][0];
        var first = up.isEmpty() ? null : up.get(0);
        Number n = first;
        up.add(null);
        up.add(1); // ERROR capture accepts only null
        down.add(5);
        Integer got = down.get(0); // ERROR yields Object
        Object g = down.get(0);
    }
}
