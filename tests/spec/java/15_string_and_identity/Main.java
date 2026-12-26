// 15.18.1 string concatenation with void, null and char arithmetic
class Main {
    static void v() {}

    void f(char c, int i, Object o) {
        String a = "" + v(); // ERROR void operand
        String b = 1 + 2 + "x" + 1 + 2;
        String d = c + i; // ERROR int sum
        String e = c + "" + i;
        String g = o + "";
        String h = o; // ERROR Object is not a String
        char k = 'a' + 1;
        char l = c + 1; // ERROR int
        final char m = 'm';
        char n = m + 1;
        int p = "abc".length() + +c;
        switch (a) {
            case "x" + "y" -> {}
            case "xy" -> {} // ERROR duplicate label
            default -> {}
        }
    }
}
