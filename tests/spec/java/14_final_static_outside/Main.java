// 8.3.1.2 a blank final is assignable only in its own initializers and constructors
class Main {
    static final int S;
    final int x;
    static { S = 1; }
    Main() { x = 1; }

    void set() {
        S = 2; // ERROR final static outside initializer
        x = 2; // ERROR final field outside constructor
        this.x = 3; // ERROR final field outside constructor
    }
    Main(Main other) {
        x = 1;
        other.x = 2; // ERROR not this object's field
    }
    static class Sub extends Main {
        Sub() {
            x = 1; // ERROR inherited final field
        }
    }
}
