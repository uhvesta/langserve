// 4.2 and 4.3 literals, primitive ranges and member access on primitives
class Main {
    void f() {
        int a = 2147483647;
        int b = -2147483648;
        int c = 0xffffffff;
        int d = 1_000_000;
        long e = 3000000000L;
        double g = 1e308;
        float h = 3.4e38f;
        char i = '\u0041';
        int j = 07;
        int k = 0b101;
        a.toString(); // ERROR int has no members
        Integer.valueOf(a).toString();
        "lit".length();
        boolean m = null; // ERROR null to boolean
        String n = null;
        var o = 1 + 1L;
          //^ type: long
        var p = 'a' + 'b';
          //^ type: int
        var q = """
            text
            """;
    }
}
