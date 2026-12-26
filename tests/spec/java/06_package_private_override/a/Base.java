// 8.4.8.1 a package-private method is not overridden from another package
package a;

public class Base {
    void hook() {}
    String kind() { return "base"; }
    public static void drive(Base b) {
        b.hook();
    }
}
