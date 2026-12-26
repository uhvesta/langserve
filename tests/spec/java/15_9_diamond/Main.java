// 15.9 diamond: inference from arguments and target, anonymous diamond, explicit constructor args
import java.util.*;

class Box<T extends Number> {
    T v;
    Box() {}
    Box(T v) { this.v = v; }
    <U> Box(U u, T t) {}
}

class Main {
    void f() {
        var a = new Box<>();
          //^ type: Box<Number>
        var b = new Box<>(1);
          //^ type: Box<Integer>
        Box<Double> c = new Box<>(1.0);
        Box<Double> d = new Box<>(1); // ERROR Integer is not Double
        new Box<>("s"); // ERROR String is not a Number
        var e = new Box<>("u", 2L);
          //^ type: Box<Long>
        Box<Integer> g = new <String>Box<Integer>("s", 1);
        new <String>Box<>("s", 1); // ERROR explicit arguments with diamond
        var h = new ArrayList<>(List.of("x"));
          //^ type: ArrayList<String>
        List<int[]> i = new ArrayList<>();
        Comparator<String> k = new Comparator<>() {
            public int compare(String x, String y) { return x.length() - y.length(); }
        };
        new Box<int>(); // ERROR primitive argument
        Map<String, Integer> m = new HashMap<>(16, 0.75f);
        new Box<?>(); // ERROR wildcard in instance creation
        new List<>(); // ERROR interface
    }
}
