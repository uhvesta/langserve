// 18.2 compatibility of inferred returns with targets, including unchecked and boxing corners
import java.util.*;
import java.util.stream.*;

class Main {
    static <T> T any() { return null; }
    static <T> T[] arr(T... t) { return t; }
    static <T extends CharSequence> T cs(T t) { return t; }
    static void str(String s) {}
    static void over(int i) {}

    void f() {
        String s = any();
        int[] ia = any();
        Integer n = any();
        str(any());
        str(cs("a"));
        str(cs(new StringBuilder())); // ERROR StringBuilder is not a String
        var a = arr(1, 2);
          //^ type: Integer[]
        Object[] o = arr("a", 1);
        String[] bad = arr("a", 1); // ERROR Integer
        var st = Stream.of(1, 2, 3).map(String::valueOf).collect(Collectors.joining(","));
          //^ type: String
        var m = Stream.of("a").collect(Collectors.toMap(k -> k, k -> k.length()));
          //^ type: Map<String,Integer>
        var g = IntStream.range(0, 3).mapToObj(i -> "x" + i).toArray(String[]::new);
          //^ type: String[]
        Stream.of("a").map(x -> x.length()).forEach(len -> len.charAt(0)); // ERROR Integer has no charAt
        double avg = Stream.of("a").mapToInt(x -> x.length()).average(); // ERROR OptionalDouble
    }
}
