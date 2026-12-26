// 10.1 and 4.10.3 array subtyping with generics, varargs overriding and clone types
import java.util.*;

class Base { void m(String... a) {} void n(int[] a) {} }
class Sub extends Base {
    @Override void m(String[] a) {}
    @Override void n(int... a) {}
}

class Main {
    static <T> T[] same(T[] a) { return a; }
    static <T> T pick(T a, T b) { return a; }

    void f(Sub s, Base b) {
        b.m("a", "b");
        s.m(new String[] {"a"});
        s.n(1, 2);
        var x = same(new Integer[0]);
          //^ type: Integer[]
        same(new int[0]); // ERROR primitive array is no T[]
        var y = pick(new int[0], new int[1]);
          //^ type: int[]
        Number[] ns = new Integer[1];
        List<?>[] ls = new ArrayList<?>[1];
        int[][] grid = {{1}, {2, 3}};
        int[] row = grid[0];
        int bad = grid[0]; // ERROR int[] is not int
        var z = grid.clone();
          //^ type: int[][]
    }
}
