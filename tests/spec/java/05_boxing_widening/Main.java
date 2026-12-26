// 5.2 and 5.3 boxing then reference widening is allowed, widening then boxing is not
import java.io.Serializable;

class Main {
    static void obj(Object o) {}
    static void num(Number n) {}
    static void boxedLong(Long l) {}
    static void prim(long l) {}
    static void cmp(Comparable<Integer> c) {}

    public static void main(String[] args) {
        int i = 5;
        obj(i);
        num(i);
        cmp(i);
        Serializable s = 'c';
        Number n = (byte) 3;
        boxedLong(i); // ERROR no int to Long
        boxedLong(5L);
        Integer box = i;
        prim(box);
        double d = box;
        Long big = 3L;
        float f = big;
        int narrow = big; // ERROR long does not narrow
        Comparable<Long> cl = 1; // ERROR Integer is not Comparable<Long>
        Object o = 1.5f;
        int back = o; // ERROR Object does not unbox implicitly
        int cast = (int) o;
        long bad = (long) box;
        Long worse = (Long) i; // ERROR int cannot cast to Long
        double dd = (double) big;
        Integer fromNull = null;
        int unboxed = fromNull;
    }
}
