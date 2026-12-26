// 8.10 records: accessors, implicit members, interfaces and forbidden members
record Point(int x, int y) implements Comparable<Point> {
    static int made;
    static Point origin() { return new Point(0, 0); }
    Point(int side) { this(side, side); }
    public int compareTo(Point o) { return x - o.x(); }
    int sum() { return this.x + y; }
}

record Generic<T extends Number>(T value, T... rest) {
    double total() {
        double d = value.doubleValue();
        for (T t : rest) d += t.doubleValue();
        return d;
    }
}

record Bad(int a) {
    int bump() { return a++; } // ERROR record fields are final
}

class Main {
    void f() {
        var p = new Point(1, 2);
        int x = p.x() + p.y + p.sum(); // ERROR y is private outside the record
        p.x = 3; // ERROR final component field
        p.getX(); // ERROR no bean getter
        var g = new Generic<>(1, 2, 3);
        Integer v = g.value();
        Integer[] r = g.rest();
        new Generic<String>("s"); // ERROR String is not a Number
        new Point(1, 2, 3); // ERROR no such constructor
        Record rec = p;
        Point o = Point.origin();
        boolean eq = p.equals(o) && p.hashCode() > 0;
    }
}
