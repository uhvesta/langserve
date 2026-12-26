// 6.6.2 protected access from another package: only through the subclass's own type
package a;

public class Base {
    protected int value;
    protected static int total;
    protected void act() {}
    protected Base() {}
    public Base(int v) { value = v; }
    int packageOnly;
    void internal() {}
    protected static class Helper {
        public Helper() {}
    }
}
