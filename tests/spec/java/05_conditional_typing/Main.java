// 15.25 conditional expressions: numeric, boolean and reference kinds
import java.util.*;

class Main {
    static <T> T pick(T t) { return t; }

    static void f(boolean b, Integer boxed, Character cbox) {
        var a = b ? 1 : 2.0;
          //^ type: double
        var c = b ? boxed : 1L;
          //^ type: long
        var d = b ? 'a' : 0;
          //^ type: char
        var e = b ? boxed : null;
          //^ type: Integer
        var g = b ? 1 : null;
          //^ type: Integer
        long h = b ? 1 : 2;
        Object o = b ? 1 : "s";
        Number n = b ? Integer.valueOf(1) : Double.valueOf(2);
        List<String> l = b ? new ArrayList<>() : List.of();
        Runnable r = b ? () -> {} : null;
        List<Integer> m = b ? pick(new LinkedList<>()) : Collections.emptyList();
        int bad = b ? 1 : "s"; // ERROR String arm
        String s = b ? "x" : 1; // ERROR int arm
        long w = b ? boxed : cbox;
        var v = b ? "x" : "y";
          //^ type: String
        byte y = b ? 1 : 200; // ERROR 200 does not fit
    }
}
