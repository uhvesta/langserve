// 18.5 inference of generic methods from arguments and from the target type
import java.util.*;

class Main {
    static <T> T id(T t) { return t; }
    static <T> List<T> empty() { return null; }
    static <T> T first(List<? extends T> l) { return null; }
    static <T> void fill(List<? super T> l, T t) {}
    static <T> T choose(T a, T b) { return a; }
    static <K, V extends List<K>> K key(V v) { return null; }
    static <T extends Number> T num() { return null; }

    void f(List<Integer> li, List<Number> ln, ArrayList<String> als) {
        var a = id("s");
          //^ type: String
        var b = empty();
          //^ type: List<Object>
        List<String> c = empty();
        List<String> d = id(empty());
        var e = first(li);
          //^ type: Integer
        Number g = first(li);
        String bad = first(li); // ERROR Integer is not a String
        fill(ln, 1);
        fill(li, 1.0); // ERROR Double into Integer list
        var h = key(als);
          //^ type: String
        var i = num();
          //^ type: Number
        Integer j = num();
        String k = num(); // ERROR String is outside the bound
        long l = id(1);
        long m = id(Integer.valueOf(1));
        Long n = id(1); // ERROR int does not box to Long
        int o = choose(1, 2);
        Object p = choose(1, "s");
        String q = choose(1, "s"); // ERROR no common String
        int r = Main.<Integer>id(1);
        Main.<String>id(1); // ERROR explicit argument mismatch
        Main.<int>id(1); // ERROR primitive type argument
    }
}
