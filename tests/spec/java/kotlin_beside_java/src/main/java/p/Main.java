package p;

// `Shape` is written in Kotlin in the same module.
class Main extends Shape {
    @Override
    public int area() { return super.area() + 1; }

    int twice(Shape s) { return 2 * s.area(); }

    String bad() { return 1; } // ERROR type-mismatch
}
