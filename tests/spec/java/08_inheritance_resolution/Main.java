// 8.2 and 8.4.8 members through generic superclass chains are substituted at each level
import java.util.*;

class A<X> {
    X x;
    List<X> xs() { return null; }
    void put(X v) {}
}

class B<Y extends Number> extends A<List<Y>> {}

class C extends B<Integer> {
    @Override void put(List<Integer> v) {}

    void f() {
        var a = x;
          //^ type: List<Integer>
        var b = xs();
          //^ type: List<List<Integer>>
        Integer i = x.get(0);
        String s = x.get(0); // ERROR Integer
        put(new ArrayList<>());
        put(1); // ERROR needs a List
    }
}

class D extends B<Integer> {
    void put(List<Number> v) {}
}

class E<Z> extends A<Z[]> {
    Z first() { return x[0]; }
    static void f(E<String> e) {
        String s = e.first();
        String[] arr = e.x;
        e.put(new String[0]);
        e.put("s"); // ERROR needs String[]
    }
}

class F extends B<String> {} // ERROR String is not a Number
