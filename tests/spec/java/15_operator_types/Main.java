// 15.15 to 15.24 operand types of unary, relational, equality and logical operators
class Main {
    interface I {}
    static final class F {}

    void f(int i, double d, boolean b, String s, Object o, Integer x, Integer y, Long z, F fin, I it) {
        boolean r = i < d;
        r = x < y;
        r = x == y;
        r = x == i;
        r = x == z; // ERROR Integer and Long are unrelated
        r = i == d;
        r = s == o;
        r = s == x; // ERROR incomparable
        r = fin == it; // ERROR final class does not implement I
        r = b & x > 0;
        r = b ^ b;
        r = s < "a"; // ERROR strings are not ordered
        r = b == i; // ERROR boolean against int
        r = !b && i; // ERROR int operand
        int n = i & 3 | i ^ 2;
        n = i << d; // ERROR shift by floating point
        n = i >> 2L;
        n = ~d; // ERROR complement of double
        d++;
        x--;
        b++; // ERROR boolean increment
        ++(i + 1); // ERROR not a variable
        final int k = 1;
        String t = s + o + null + 'c' + 1.5 + b;
        t = null + null; // ERROR no String operand
        n = +'a' + -x;
        r = o instanceof String str && str.isEmpty() || s.isEmpty();
    }
}
