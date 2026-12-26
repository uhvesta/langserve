// 15.12.2 the three phases: strict, loose with boxing, then varargs
class Main {
    static int m(long a) { return 1; }
    static String m(Integer a) { return ""; }

    static int n(Object a) { return 1; }
    static String n(int... a) { return ""; }

    static int p(Integer a) { return 1; }
    static String p(int... a) { return ""; }

    static int q(long a, Integer b) { return 1; }
    static String q(Integer a, long b) { return ""; }

    static int r(double d) { return 1; }
    static String r(Object o) { return ""; }

    void f(int i, byte b, Integer boxed) {
        var a = m(i);
          //^ type: int
        var c = n(i);
          //^ type: int
        var d = n();
          //^ type: String
        var e = p(i);
          //^ type: int
        var g = m(b);
          //^ type: int
        var h = m(boxed);
          //^ type: String
        var j = r('c');
          //^ type: int
        var k = r(boxed);
          //^ type: String
        var l = n(i, i);
          //^ type: String
        q(i, i); // ERROR neither is more specific
        q(boxed, i);
        q(i, boxed);
        q(boxed, boxed); // ERROR both need one unboxing
        m("s"); // ERROR no applicable method
        m(); // ERROR wrong arity
    }
}
