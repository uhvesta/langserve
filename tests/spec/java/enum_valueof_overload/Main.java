// 8.9.3: the implicit valueOf(String) is there beside a declared overload
enum Proto {
    TCP4, UDP4;

    public static Proto valueOf(byte b) { return b == 1 ? TCP4 : UDP4; }

    enum Family {
        IN, OUT;
        static Family valueOf(byte b) { return b == 0 ? IN : OUT; }
    }
}

class Main {
    static void f(String s, byte b) {
        Proto x = Proto.valueOf(s);
        Proto y = Proto.valueOf(b);
        var z = Proto.Family.valueOf("IN");
          //^ type: Family
        Proto.valueOf(1.5); // ERROR neither overload takes a double
    }
}
