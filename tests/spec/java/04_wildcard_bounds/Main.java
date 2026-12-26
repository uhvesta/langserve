// 4.5.1 type arguments must be within bounds, wildcards against declared bounds
import java.util.*;

class Main {
    static class N<T extends Number> {
        T get() { return null; }
    }

    static class S<T extends Comparable<? super T>> {}

    void f(N<?> any) {
        Number n = any.get();
        N<? extends Integer> a = null;
        N<? super Integer> b = null;
        N<? extends Object> c = any;
        N<? extends String> d = null; // ERROR String is outside Number
        N<String> e = null; // ERROR out of bounds
        N<int[]> g = null; // ERROR out of bounds
        List<int> h = null; // ERROR primitive argument
        S<java.sql.Date> s = null;
        S<Object> t = null; // ERROR Object is not comparable
        Map<String> m = null; // ERROR wrong number of arguments
        String<Integer> x = null; // ERROR String is not generic
        Integer i = a.get();
        Number j = b.get();
        Integer k = b.get(); // ERROR only the declared bound is known
    }
}
