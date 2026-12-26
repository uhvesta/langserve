// 10 arrays: declarators, members, covariance, initializers and generic creation
import java.util.*;

class Main {
    int[] a[], b;

    static <T> void gen() {
        Object o = new T[1]; // ERROR generic array creation
    }

    void f() {
        a = new int[1][2];
        b = new int[1];
        b = a; // ERROR int[][] to int[]
        int len = a.length + a[0].length;
        a.length = 3; // ERROR length is final
        int[] c = b.clone();
        int[][] d = a.clone();
        String s = b.toString() + a.getClass();
        int x = b['a'];
        byte bt = 1;
        short sh = 2;
        int y = b[bt] + b[sh];
        int z = b[1L]; // ERROR long index
        Object[] oa = new String[1];
        oa[0] = 1;
        byte[] by = {1, 2, 127};
        byte[] bz = {128}; // ERROR out of range
        char[][] cc = {{'a'}, {}, null};
        long[] ls = {1, 'b'};
        Integer[] is = {1, null};
        Object any = new int[] {1};
        List<String>[] bad = new List<String>[1]; // ERROR generic array
        List<?>[] ok = new List<?>[1];
        var v = new int[] {1};
        var w = {1, 2}; // ERROR var needs an explicit type
        int[] neg = new int[-1];
        for (int[] row : a) for (int cell : row) {}
        for (long q : b) {}
        for (Integer boxed : b) {}
        for (String t : b) {} // ERROR int is not a String
    }
}
