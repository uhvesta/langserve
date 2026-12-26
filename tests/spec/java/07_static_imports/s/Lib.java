// 7.5.3 static members to import: fields, overloaded methods and a member type
package s;

public class Lib {
    public static int size = 3;
    public static String of(int i) { return "i"; }
    public static String of(String s) { return s; }
    public static class Nested {}
    public int instance;
    static int hidden;
    public static int Twin = 1;
    public static String Twin() { return ""; }
}
