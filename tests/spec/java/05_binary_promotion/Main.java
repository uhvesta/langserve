// 5.6 and 15 numeric promotion: result types of operators, compound assignment narrows silently
class Main {
    static void f(byte b, short s, char c, int i, long l, float f, Integer boxed) {
        var a = b + b;
          //^ type: int
        var d = s * c;
          //^ type: int
        var e = i + l;
          //^ type: long
        var g = l * f;
          //^ type: float
        var h = true ? b : s;
          //^ type: short
        var j = -b;
          //^ type: int
        var k = b << l;
          //^ type: int
        var m = l >>> i;
          //^ type: long
        var n = boxed + 1;
          //^ type: int
        var p = "" + c;
          //^ type: String
        var q = ~c;
          //^ type: int
        b += 1;
        s *= 2.5;
        c++;
        b = b + 1; // ERROR int to byte
        s = -s; // ERROR int to short
        boxed++;
        boxed += 1;
        Byte bb = 1;
        bb += 1; // ERROR int sum cannot box to Byte
        bb++;
        i += "x"; // ERROR String into int
        String t = "v";
        t += i;
        t += null;
        t -= 1; // ERROR minus on String
        boolean z = boxed == i;
        z = "a" == boxed; // ERROR incomparable
        z = i == null; // ERROR primitive against null
        z = boxed == null;
        z = b & 1; // ERROR int result
        z &= i > 0;
        z = !i; // ERROR not on int
    }
}
